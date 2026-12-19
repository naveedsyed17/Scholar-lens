"""
Generates two short, fake-but-realistic "research paper" PDFs for
demoing ScholarLens locally (upload, extraction, Q&A, comparison).
Run: python scripts/make_sample_pdfs.py
"""
import os

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "sample_data")
os.makedirs(OUT_DIR, exist_ok=True)

styles = getSampleStyleSheet()
title_style = ParagraphStyle("TitleX", parent=styles["Title"], fontSize=15)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceBefore=10)
body = ParagraphStyle("BodyX", parent=styles["Normal"], fontSize=10, leading=14)


def build(filename, title, authors, sections):
    doc = SimpleDocTemplate(os.path.join(OUT_DIR, filename), pagesize=letter,
                             topMargin=54, bottomMargin=54, leftMargin=54, rightMargin=54)
    story = [Paragraph(title, title_style), Spacer(1, 6),
             Paragraph(authors, body), Spacer(1, 14)]
    for heading, text in sections:
        story.append(Paragraph(heading, h2))
        story.append(Spacer(1, 4))
        story.append(Paragraph(text, body))
        story.append(Spacer(1, 8))
    doc.build(story)
    print(f"Wrote {filename}")


paper_a_sections = [
    ("Abstract",
     "Sentiment analysis on social media text remains challenging due to informal "
     "language, sarcasm, and code-mixing. We propose a lightweight transformer-based "
     "classifier, TinySent, that achieves competitive accuracy while running efficiently "
     "on consumer hardware. TinySent combines a distilled BERT encoder with a "
     "convolutional attention pooling layer."),
    ("1. Introduction",
     "Understanding public sentiment expressed in short-form text such as tweets and "
     "reviews is valuable for applications ranging from brand monitoring to public health "
     "surveillance. Large transformer models achieve strong accuracy but are expensive to "
     "deploy at scale. This paper studies whether a distilled, lightweight model can close "
     "most of the accuracy gap while being cheap enough to run in real time."),
    ("2. Methodology",
     "TinySent uses a 6-layer distilled BERT encoder (66M parameters) followed by a "
     "convolutional attention pooling layer that aggregates token representations into a "
     "single sentence embedding, which is passed to a 3-class softmax classifier "
     "(positive, negative, neutral). The model is fine-tuned end-to-end with a learning "
     "rate of 2e-5 for 4 epochs using the AdamW optimizer."),
    ("3. Dataset",
     "We use the SST-5 dataset augmented with 50,000 labeled tweets collected from a "
     "public Twitter sentiment corpus, re-labeled into 3 classes for consistency. The "
     "combined dataset contains 68,400 training examples, 8,500 validation examples, and "
     "8,500 test examples."),
    ("4. Results",
     "TinySent achieves 87.3% accuracy on the held-out test set, compared to 89.1% for "
     "full BERT-base and 81.6% for a bag-of-words logistic regression baseline. TinySent "
     "runs 4.2x faster than BERT-base on CPU inference, with 60% fewer parameters."),
    ("5. Limitations",
     "TinySent struggles with sarcasm and mixed-sentiment sentences, where accuracy drops "
     "to 71.4%. The model was evaluated only on English text and may not generalize to "
     "code-mixed or multilingual social media content."),
    ("6. Future Work",
     "Future work includes extending TinySent to multilingual settings, exploring "
     "sarcasm-aware pretraining objectives, and testing knowledge distillation from "
     "larger instruction-tuned models to further close the accuracy gap."),
]

paper_b_sections = [
    ("Abstract",
     "We introduce SentGraph, a graph neural network approach to sentiment classification "
     "that models a sentence as a dependency graph rather than a flat token sequence. "
     "SentGraph propagates sentiment cues along syntactic edges, improving performance on "
     "sentences with negation and contrastive conjunctions."),
    ("1. Introduction",
     "Standard transformer classifiers treat text as a linear sequence and can struggle "
     "with sentiment flips caused by negation ('not good') or contrast ('good but "
     "overpriced'). We hypothesize that explicitly modeling syntactic structure via graph "
     "neural networks helps a classifier reason about how sentiment words interact."),
    ("2. Methodology",
     "Each input sentence is parsed into a dependency tree using a standard parser. Word "
     "embeddings are initialized from GloVe and refined with 3 layers of graph attention "
     "network (GAT) message passing along dependency edges. The final graph-level "
     "representation is mean-pooled and classified with a 3-class softmax head."),
    ("3. Dataset",
     "SentGraph is trained and evaluated on SST-5 (Stanford Sentiment Treebank) reduced "
     "to 3 classes, with 62,000 training sentences, 7,500 validation sentences, and 7,500 "
     "test sentences. No external social media data is used."),
    ("4. Results",
     "SentGraph achieves 88.6% accuracy overall, and notably 84.2% accuracy on the subset "
     "of test sentences containing negation, compared to 74.8% for a standard BERT-base "
     "baseline on the same subset. Overall accuracy is comparable to BERT-base (89.1%)."),
    ("5. Limitations",
     "Dependency parsing errors propagate directly into classification errors, and the "
     "graph construction step adds preprocessing latency that makes SentGraph slower than "
     "sequence-only models at inference time. The model has not been tested on informal "
     "or social media text."),
    ("6. Future Work",
     "Planned future work includes replacing the external dependency parser with a "
     "jointly-trained graph structure predictor, and evaluating SentGraph on noisier, "
     "informal text such as tweets and product reviews."),
]

build(
    "sample_paper_A_tinysent.pdf",
    "TinySent: A Lightweight Transformer for Efficient Sentiment Classification",
    "A. Rao, K. Fernandes, M. Chen — Dept. of Computer Science",
    paper_a_sections,
)

build(
    "sample_paper_B_sentgraph.pdf",
    "SentGraph: Graph Attention Networks for Structure-Aware Sentiment Analysis",
    "P. Nakamura, S. Osei, L. Bianchi — Institute of Language Technology",
    paper_b_sections,
)
