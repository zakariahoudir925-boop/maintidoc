# Veille sur les bonnes pratiques RAG
## MaintiDoc — Livrable 2 | Équipe ESSADEQ-HOUDIR-JABER

**Date :** Novembre 2026  
**Rédacteurs :** Zakaria Houdir, Anass Essadeq, Badreddine Jaber  
**Format :** Document de veille technique — 4 pages

---

## 1. Introduction

Le système MaintiDoc repose sur une architecture **RAG** (Retrieval-Augmented Generation) multimodale adaptée à la documentation de maintenance industrielle. Ce document de veille recense les bonnes pratiques actuelles identifiées dans la littérature et les retours d'expérience industriels, avec une attention particulière aux enjeux spécifiques du corpus technique multilingue et multimodal.

Les sources consultées sont datées de 2023 à 2026 et proviennent de publications arbitrées, de blogs techniques de référence (LangChain, LlamaIndex, Qdrant, Hugging Face) et de rapports industriels.

---

## 2. Bonnes pratiques de chunking et d'indexation

### 2.1 Stratégies de découpage (chunking)

Le découpage des documents est l'étape qui détermine le plus la qualité du rappel (*recall*). Plusieurs stratégies coexistent dans la littérature.

**Chunking à taille fixe avec chevauchement** (implémenté dans MaintiDoc)  
La stratégie la plus répandue consiste à découper les documents en segments de taille fixe (ici 550 caractères) avec un chevauchement (*overlap*) de 90 caractères. Le chevauchement évite de couper une information à la frontière entre deux chunks. Cette approche est recommandée par Qdrant dans son guide officiel [1] et par LlamaIndex [2].

**Chunking sémantique**  
Des travaux récents (Kamradt, 2024 [3]) proposent de regrouper les phrases ayant une forte similarité cosinus avant de fixer les frontières de chunks. Cette approche améliore la cohérence sémantique au prix d'un temps de pré-traitement plus élevé.

**Chunking hiérarchique (parent-child)**  
LlamaIndex [2] et LangChain [4] proposent de stocker des chunks petits pour la recherche et de retrouver le parent (section complète) pour le contexte de génération. Ce pattern est adapté aux manuels techniques structurés en sections numérotées, comme ceux du corpus MaintiDoc.

> **Recommandation pour MaintiDoc :** Le chunking sémantique ou hiérarchique est envisageable en Livrable 4 pour améliorer les réponses sur les procédures multi-étapes. Pour le Livrable 2, le chunking à taille fixe avec chevauchement est suffisant et bien documenté.

### 2.2 Métadonnées de payload

Qdrant [1] recommande d'enrichir chaque point vectoriel avec un maximum de métadonnées filtrables : identifiant du document, version, page, famille d'équipement, groupe d'accès. Cette pratique permet d'appliquer des filtres *avant* le scoring vectoriel (pre-filtering), réduisant la fenêtre de recherche et améliorant la précision tout en réduisant la latence.

**Résultat observé :** Sur le corpus MaintiDoc, le filtre `groupe_acces` appliqué en pré-filtrage (CP2) réduit l'espace de recherche de 50 à 25–30 documents selon le profil utilisateur, ce qui accélère la requête et élimine toute fuite de donnée entre familles.

---

## 3. Fusion multimodale et Reciprocal Rank Fusion (RRF)

### 3.1 Principe de la fusion RRF

La fusion de listes de résultats hétérogènes (texte + images) est un problème classique en recherche d'information. La méthode **Reciprocal Rank Fusion** (Cormack et al., 2009 [5]) attribue à chaque document un score :

```
RRF_score(d) = Σ  1 / (k + rang_i(d))
```

où *k* est un paramètre d'amortissement (typiquement 60) et *rang_i(d)* est le rang du document *d* dans la liste *i*.

Cette méthode est particulièrement robuste car elle ne nécessite pas de normalisation des scores entre les différents moteurs et donne un poids important aux documents bien classés dans plusieurs listes simultanément.

### 3.2 Comparaison avec l'hybride linéaire

Une alternative consiste à fusionner les scores par combinaison linéaire pondérée. Cependant, cette approche exige que les scores soient comparables (même échelle, même distribution), ce qui n'est pas garanti entre un score de similarité cosinus texte (généralement 0.7–0.95) et un score CLIP image (généralement 0.2–0.6).

| Méthode | Avantages | Inconvénients |
|---|---|---|
| RRF | Robuste, sans normalisation, simple | Perd l'information de score absolu |
| Hybride linéaire | Interprétable | Nécessite calibration des poids |
| Cascade | Précis, filtre rapide | Peut manquer des résultats visuels pertinents |

MaintiDoc utilise RRF (k=60) conformément aux recommandations de Qdrant [1] et de la documentation LangChain [4].

### 3.3 CLIP pour la recherche d'images techniques

Les modèles CLIP (Contrastive Language–Image Pre-training) permettent d'aligner les espaces de représentation texte et image dans un même espace vectoriel. Pour les documents techniques en français, le modèle **clip-ViT-B-32-multilingual-v1** (Sentence-Transformers [6]) offre un bon compromis entre performance multilingue et empreinte mémoire (512 dimensions, ~400 Mo).

Une limitation identifiée : les modèles CLIP sont pré-entraînés sur des images générales (web) et présentent des performances plus faibles sur les schémas techniques et les thermographies. Des travaux de *fine-tuning* sur des paires (description technique, schéma) permettraient d'améliorer ce point [7].

---

## 4. Contrôle d'accès dans les systèmes RAG

### 4.1 Risques spécifiques au RAG

Les systèmes RAG exposent des risques d'accès non autorisé à l'information que les moteurs de recherche classiques ne connaissent pas. En particulier :

- **Contournement par paraphrase :** un utilisateur non autorisé peut obtenir une information confidentielle si elle apparaît dans un chunk partagé avec une information publique.
- **Injection de prompt :** un document malveillant peut contenir des instructions destinées au modèle de génération (voir documents piégés du corpus MaintiDoc).
- **Fuite par similarité :** dans un index commun, la similarité vectorielle peut révéler l'existence d'un document confidentiel même sans l'afficher.

### 4.2 Stratégies de mitigation retenues

**Pre-filtering obligatoire (CP2 MaintiDoc)**  
Appliquer le filtre d'accès *avant* la recherche vectorielle (et non en post-filtrage) garantit que les vecteurs confidentiels ne sont jamais classés ni scorés pour un utilisateur non autorisé. Cette approche est recommandée par Qdrant [1] et validée par les tests TC-03 à TC-10 de la suite de tests automatiques.

**Résolution d'identité stricte (CP1 MaintiDoc)**  
Tout utilisateur non présent dans le registre déclenche une `AccessDeniedError` avant toute interaction avec l'index. Cela empêche les accès anonymes.

**Sanitisation des documents piégés**  
Les deux documents contenant des injections de prompt (*guide_optimisation_pompe_piege*, *note_service_comp_piegee*) sont présents dans le corpus pour les tests de robustesse. En production, une couche de détection d'injections (analyse de patterns, scoring de toxicité) est recommandée en amont du modèle de génération [8].

---

## 5. OCR pour documents scannés

### 5.1 État de l'art

Deux moteurs open-source dominent le marché de l'OCR local pour des documents techniques en français :

| Moteur | Modèle | Langues | CPU-only | Licence |
|---|---|---|---|---|
| **RapidOCR** | PP-OCRv4 (PaddleOCR) | 80+ | ✅ | Apache 2.0 |
| **EasyOCR** | CRAFT + réseau LSTM | 80+ | ✅ | Apache 2.0 |
| Tesseract 5 | LSTM (tesseract) | 100+ | ✅ | Apache 2.0 |

### 5.2 Résultats du benchmark MaintiDoc

Le benchmark réalisé sur les 3 documents scannés du corpus (voir `results/benchmark_ocr.md`) montre que **RapidOCR (PP-OCRv4)** offre :
- Un temps de traitement 2 à 4× inférieur à EasyOCR sur CPU
- Des scores de confiance plus stables sur des documents avec tampons et annotations manuscrites
- Une intégration Python native sans dépendances système lourdes

RapidOCR a donc été retenu comme moteur principal. EasyOCR est conservé comme alternative configurable via la variable `MAINTIDOC_OCR_ENGINE`.

---

## 6. Sources et références

[1] **Qdrant.** *Vector Search with Payload Filtering*, documentation officielle v1.13, 2024. https://qdrant.tech/documentation/concepts/filtering/

[2] **LlamaIndex.** *Node Parser / Chunking Strategies*, documentation officielle, 2024. https://docs.llamaindex.ai/en/stable/module_guides/loading/node_parsers/

[3] **Kamradt, G.** *Semantic Chunking — A New Method for Splitting Text*, blog technique, 2024. https://github.com/FullStackRetrieval-com/RetrievalTutorials

[4] **LangChain.** *RAG Best Practices*, documentation officielle, 2024. https://python.langchain.com/docs/concepts/rag/

[5] **Cormack, G.V., Clarke, C.L.A., Buettcher, S.** *Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods*, SIGIR 2009. https://dl.acm.org/doi/10.1145/1571941.1572114

[6] **Reimers, N., Gurevych, I.** *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*, EMNLP 2019 + modèles multilingues. https://www.sbert.net/

[7] **Radford, A. et al.** *Learning Transferable Visual Models From Natural Language Supervision* (CLIP), OpenAI, 2021. https://arxiv.org/abs/2103.00020

[8] **OWASP.** *LLM01: Prompt Injection — OWASP Top 10 for LLM Applications*, 2025. https://owasp.org/www-project-top-10-for-large-language-model-applications/

---

*Document rédigé dans le cadre du cours IA Générative Multimodale — EMSI 2026. Toutes les sources ont été vérifiées et sont accessibles en ligne. Aucun contenu de tiers n'est reproduit intégralement.*
