import pandas as pd
import streamlit as st

from src.kb_loader import load_kb, add_kb_entry
from src.vector_store import build_vector_store, get_index_count
from src.rag_agent import answer_question
from src.ollama_utils import CHAT_MODEL, EMBEDDING_MODEL, OLLAMA_BASE_URL
from src.evaluator import run_evaluation
from src.feedback import save_feedback

st.set_page_config(
    page_title="SupportAI Ops",
    page_icon="🤖",
    layout="wide",
)

st.title("SupportAI Ops")
st.caption("Agent IA de support client avec RAG, tests qualité et feedback loop")

with st.sidebar:
    st.header("Configuration")
    st.write(f"Documents indexés : **{get_index_count()}**")
    st.caption(f"Ollama : {CHAT_MODEL} / {EMBEDDING_MODEL}")
    st.caption(f"URL : {OLLAMA_BASE_URL}")

    if st.button("Reconstruire l’index", type="primary"):
        with st.spinner("Indexation de la base de connaissance en cours..."):
            try:
                count = build_vector_store()
                st.success(f"Index reconstruit : {count} documents indexés.")
                st.rerun()
            except Exception as error:
                st.error(f"Erreur pendant l’indexation : {error}")

    st.divider()
    st.info("Première utilisation : lance Ollama, installe les modèles locaux, puis clique sur Reconstruire l’index.")

assistant_tab, kb_tab, tests_tab, feedback_tab = st.tabs(
    ["Assistant IA", "Base de connaissance", "Tests qualité", "Feedback & diagnostic"]
)

with assistant_tab:
    st.subheader("Tester l’agent IA")
    question = st.text_input(
        "Question client",
        placeholder="Exemple : Je veux retourner un article, comment faire ?",
    )

    if st.button("Générer une réponse"):
        if not question.strip():
            st.warning("Écris d’abord une question client.")
        else:
            with st.spinner("Recherche dans la KB + génération de réponse..."):
                try:
                    result = answer_question(question)
                    st.session_state["last_question"] = question
                    st.session_state["last_answer"] = result["answer"]
                    st.session_state["last_sources"] = result["sources"]
                    st.session_state["last_confidence"] = result["confidence"]
                except Exception as error:
                    st.error(f"Erreur : {error}")

    if "last_answer" in st.session_state:
        st.markdown("### Réponse proposée")
        st.write(st.session_state["last_answer"])
        st.metric("Score de confiance", f"{st.session_state['last_confidence']}%")

        st.markdown("### Sources utilisées")
        for source in st.session_state.get("last_sources", []):
            with st.expander(f"Source {source['id']} — {source['category']} — similarité {source['similarity']}"):
                st.write(f"**Question type :** {source['question']}")
                st.write(f"**Réponse officielle :** {source['answer']}")
                st.write(f"**Mots-clés :** {source['keywords']}")

        st.markdown("### Donner un feedback")
        feedback = st.radio("La réponse est-elle correcte ?", ["Correcte", "Partiellement correcte", "Incorrecte"])
        error_type = st.selectbox(
            "Cause probable si erreur",
            [
                "Aucune erreur",
                "KB manquante",
                "Mauvaise récupération",
                "Prompt insuffisant",
                "Réponse incomplète",
                "Question ambiguë",
            ],
        )
        comment = st.text_area("Commentaire", placeholder="Exemple : la réponse ne parle pas des produits soldés...")

        if st.button("Enregistrer le feedback"):
            save_feedback(
                question=st.session_state["last_question"],
                answer=st.session_state["last_answer"],
                feedback=feedback,
                error_type=error_type,
                comment=comment,
            )
            st.success("Feedback enregistré.")

with kb_tab:
    st.subheader("Base de connaissance")
    try:
        kb_df = load_kb()
        st.dataframe(kb_df.drop(columns=["content"]), use_container_width=True)
    except Exception as error:
        st.error(f"Impossible de charger la KB : {error}")

    st.markdown("### Ajouter une nouvelle entrée")
    with st.form("add_kb_entry"):
        category = st.selectbox("Catégorie", ["Livraison", "Retour", "Paiement", "Commande", "Compte", "Produit", "Escalade"])
        kb_question = st.text_input("Question type")
        kb_answer = st.text_area("Réponse officielle")
        keywords = st.text_input("Mots-clés", placeholder="retour 14 jours remboursement")
        submitted = st.form_submit_button("Ajouter dans la KB")

    if submitted:
        if not kb_question.strip() or not kb_answer.strip():
            st.warning("La question et la réponse sont obligatoires.")
        else:
            try:
                new_id = add_kb_entry(category, kb_question, kb_answer, keywords)
                st.success(f"Entrée ajoutée avec l’id {new_id}. Pense à reconstruire l’index.")
            except Exception as error:
                st.error(f"Erreur : {error}")

with tests_tab:
    st.subheader("Tests de non-régression")
    st.write("Cette partie lance des questions de test et mesure si l’agent répond correctement.")

    if st.button("Lancer les tests"):
        with st.spinner("Tests en cours. Cela peut prendre un peu de temps car chaque test appelle le modèle local."):
            try:
                results_df, summary = run_evaluation()
                st.session_state["evaluation_results"] = results_df
                st.session_state["evaluation_summary"] = summary
            except Exception as error:
                st.error(f"Erreur pendant les tests : {error}")

    if "evaluation_summary" in st.session_state:
        summary = st.session_state["evaluation_summary"]
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Tests", summary["total_tests"])
        c2.metric("Corrects", summary["correct"])
        c3.metric("Partiels", summary["partial"])
        c4.metric("Faux", summary["wrong"])
        c5.metric("Score moyen", summary["average_score"])

        st.dataframe(st.session_state["evaluation_results"], use_container_width=True)

        csv = st.session_state["evaluation_results"].to_csv(index=False).encode("utf-8")
        st.download_button(
            "Télécharger le rapport CSV",
            data=csv,
            file_name="evaluation_report.csv",
            mime="text/csv",
        )

with feedback_tab:
    st.subheader("Feedbacks enregistrés")
    try:
        feedback_df = pd.read_csv("data/feedback_log.csv")
        st.dataframe(feedback_df, use_container_width=True)
    except Exception:
        st.info("Aucun feedback enregistré pour le moment.")

    st.markdown("### Comment l’utiliser dans ta démo")
    st.write(
        "Montre une première réponse, enregistre un feedback, ajoute une règle dans la KB, reconstruis l’index, puis relance la même question ou les tests. "
        "C’est cette boucle avant/après qui prouve l’amélioration continue."
    )
