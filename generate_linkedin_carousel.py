import os
from PIL import Image, ImageDraw, ImageFont


def draw_wrapped_text(draw, text, font, fill, x, y, max_width, line_spacing=6):
    words = text.split()
    lines = []
    curr = ""
    for w in words:
        test = (curr + " " + w).strip()
        bbox = font.getbbox(test)
        if (bbox[2] - bbox[0]) <= max_width:
            curr = test
        else:
            if curr:
                lines.append(curr)
            curr = w
    if curr:
        lines.append(curr)

    curr_y = y
    for line in lines:
        draw.text((x, curr_y), line, fill=fill, font=font)
        bbox = font.getbbox(line)
        curr_y += (bbox[3] - bbox[1]) + line_spacing
    return curr_y


def create_carousel():
    base_dir = r"C:\ag-prg\rag-eval-suite"
    output_pdf = os.path.join(base_dir, "LinkedIn_Carousel_RAG_Evaluation_Suite.pdf")
    output_slides_dir = os.path.join(base_dir, "carousel_slides")
    os.makedirs(output_slides_dir, exist_ok=True)

    W, H = 1080, 1080
    font_dir = r"C:\Windows\Fonts"

    f_hero = ImageFont.truetype(os.path.join(font_dir, "segoeuib.ttf"), 46)
    f_title = ImageFont.truetype(os.path.join(font_dir, "segoeuib.ttf"), 30)
    f_card_title = ImageFont.truetype(os.path.join(font_dir, "segoeuib.ttf"), 20)
    f_sub = ImageFont.truetype(os.path.join(font_dir, "segoeui.ttf"), 17)
    f_badge = ImageFont.truetype(os.path.join(font_dir, "segoeuib.ttf"), 13)
    f_pill = ImageFont.truetype(os.path.join(font_dir, "segoeuib.ttf"), 15)
    f_pill_sub = ImageFont.truetype(os.path.join(font_dir, "segoeui.ttf"), 13)
    f_footer = ImageFont.truetype(os.path.join(font_dir, "segoeui.ttf"), 13)
    f_mono = ImageFont.truetype(os.path.join(font_dir, "consola.ttf"), 14)
    f_mono_sm = ImageFont.truetype(os.path.join(font_dir, "consola.ttf"), 13)

    slides = []

    # ==========================================
    # SLIDE 1: COVER SLIDE
    # ==========================================
    s1 = Image.new("RGB", (W, H), (11, 17, 32))
    d1 = ImageDraw.Draw(s1)
    d1.rectangle((0, 0, W, 8), fill=(139, 92, 246))

    d1.rounded_rectangle((60, 50, 420, 86), radius=8, fill=(30, 41, 59), outline=(51, 65, 85))
    d1.text((75, 60), "PROJECT 7 • AI ENGINEERING PORTFOLIO", fill=(167, 139, 250), font=f_badge)
    d1.text((W - 160, 60), "Slide 1 of 8", fill=(148, 163, 184), font=f_badge)

    d1.text((60, 115), "Automated RAG\nEvaluation Suite", fill=(248, 250, 252), font=f_hero, spacing=10)
    d1.text((60, 235), "Pytest-Style CI Quality Gates for Faithfulness, Hallucination, Recall & Precision@K", fill=(148, 163, 184), font=f_sub)

    cards = [
        ("01", "Claim-Level Faithfulness Audit", "Decomposes LLM outputs into atomic assertions and verifies entailment against vector chunks.", (16, 185, 129)),
        ("02", "Numeric & Polarity Hallucination Trap", "Catches fabricated percentages, currency figures, and negation inversions naive similarity misses.", (239, 68, 68)),
        ("03", "Context Recall & Precision@K", "Isolates Retriever coverage gaps vs. ranking noise burying relevant evidence at position 4.", (56, 189, 248)),
        ("04", "Pytest CI Assertion SDK", "Drop-in assert_rag_test(...) failing CI builds with exact unsupported claims & root diagnosis.", (168, 85, 247)),
    ]

    card_w, card_h = 460, 175
    positions = [(60, 290), (560, 290), (60, 485), (560, 485)]

    for (c_num, c_title, c_desc, c_accent), (cx, cy) in zip(cards, positions):
        d1.rounded_rectangle((cx, cy, cx + card_w, cy + card_h), radius=14, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
        d1.rounded_rectangle((cx + 18, cy + 18, cx + 58, cy + 46), radius=6, fill=(30, 41, 59), outline=c_accent)
        d1.text((cx + 28, cy + 24), c_num, fill=c_accent, font=f_badge)
        d1.text((cx + 70, cy + 22), c_title, fill=(248, 250, 252), font=f_card_title)
        draw_wrapped_text(d1, c_desc, f_sub, (148, 163, 184), cx + 20, cy + 68, card_w - 40, line_spacing=5)

    d1.rounded_rectangle((60, 685, W - 60, 835), radius=16, fill=(17, 24, 39), outline=(139, 92, 246), width=2)
    d1.text((90, 708), "STOP VIBE-CHECKING RAG APPS — SHIP WITH DETERMINISTIC CI GATES", fill=(192, 132, 252), font=f_badge)
    d1.text((90, 736), "Swipe through to see how atomic NLI claim verification, numeric anchor vetoes,\nRAGAS-style Precision@K, and Pytest gates pinpoint exact RAG failure modes.", fill=(226, 232, 240), font=f_sub, spacing=6)
    d1.text((90, 794), "FastAPI • Pytest SDK • Gemini 2.0 Hybrid Judge • NLI Claim Engine • Docker", fill=(148, 163, 184), font=f_footer)

    d1.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d1.text((60, H - 65), "Source Code: github.com/jayshreeganesh/rag-eval-suite", fill=(100, 116, 139), font=f_footer)
    d1.text((W - 270, H - 65), "Swipe for Challenge ->", fill=(167, 139, 250), font=f_pill)
    s1.save(os.path.join(output_slides_dir, "slide_1.png"))
    slides.append(s1)

    # ==========================================
    # SLIDE 2: WHY VIBE-CHECKING RAG FAILS
    # ==========================================
    s2 = Image.new("RGB", (W, H), (11, 17, 32))
    d2 = ImageDraw.Draw(s2)
    d2.rounded_rectangle((60, 50, 270, 80), radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
    d2.text((75, 57), "PILLAR 01: THE CHALLENGE", fill=(167, 139, 250), font=f_badge)
    d2.text((W - 160, 57), "Slide 2 of 8", fill=(148, 163, 184), font=f_badge)

    d2.text((60, 100), "Why 'Looks Good to Me' Fails in Production RAG", fill=(248, 250, 252), font=f_title)
    d2.text((60, 142), "Changing a chunk size, top-K, or prompt template silently breaks accuracy without automated evals.", fill=(148, 163, 184), font=f_sub)

    d2.rounded_rectangle((60, 195, 520, 765), radius=14, fill=(15, 23, 42), outline=(239, 68, 68), width=2)
    d2.text((85, 218), "MANUAL VIBE-CHECKING", fill=(244, 63, 94), font=f_card_title)
    d2.rounded_rectangle((360, 216, 495, 244), radius=6, fill=(69, 10, 10))
    d2.text((374, 222), "BLIND SPOTS", fill=(248, 113, 113), font=f_badge)
    d2.text((85, 256), "Hidden failure patterns in LLM apps:", fill=(148, 163, 184), font=f_sub)

    bad_items = [
        ("Cosine Similarity Trap", "99.99% uptime vs 99.95% uptime scores 0.96 cosine similarity while violating SLA terms."),
        ("Silent Retriever Drift", "Wrong embedding model update drops recall while generator confidently fabricates answers."),
        ("Ranking Noise Tax", "Burying the target fact under 4 irrelevant chunks dilutes attention and spikes token bills."),
        ("Zero CI Regressions", "Teams deploy prompt edits blindly without automated pass/fail Pytest merge bars.")
    ]
    for idx, (btitle, bdesc) in enumerate(bad_items):
        iy = 295 + idx * 110
        d2.rounded_rectangle((85, iy, 495, iy + 96), radius=8, fill=(30, 41, 59))
        d2.text((100, iy + 14), f"- {btitle}", fill=(254, 202, 202), font=f_pill)
        draw_wrapped_text(d2, bdesc, f_pill_sub, (203, 213, 225), 100, iy + 42, 380, line_spacing=4)

    d2.rounded_rectangle((560, 195, 1020, 765), radius=14, fill=(15, 23, 42), outline=(16, 185, 129), width=2)
    d2.text((585, 218), "RAG EVALUATION SUITE", fill=(52, 211, 153), font=f_card_title)
    d2.rounded_rectangle((835, 216, 995, 244), radius=6, fill=(6, 78, 59))
    d2.text((852, 222), "PYTEST CI GATES", fill=(110, 231, 183), font=f_badge)
    d2.text((585, 256), "Systematic engineering diagnostics:", fill=(148, 163, 184), font=f_sub)

    good_items = [
        ("Strict Fact-Anchor Veto", "Verifies every number, percentage, year, and dollar amount explicitly against context."),
        ("Claim-Level NLI Audit", "Flags individual ungrounded sentences while preserving valid paraphrases and abstentions."),
        ("Retriever vs Generator", "Pinpoints whether failures come from Retrieval Recall, Ranking Noise, or Generation."),
        ("Milliseconds CI Execution", "Deterministic NLI runs in <2ms per test; blends Gemini 2.0 Judge when enabled.")
    ]
    for idx, (gtitle, gdesc) in enumerate(good_items):
        iy = 295 + idx * 110
        d2.rounded_rectangle((585, iy, 995, iy + 96), radius=8, fill=(30, 41, 59))
        d2.text((600, iy + 14), f"+ {gtitle}", fill=(187, 247, 208), font=f_pill)
        draw_wrapped_text(d2, gdesc, f_pill_sub, (203, 213, 225), 600, iy + 42, 380, line_spacing=4)

    d2.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d2.text((60, H - 65), "Treating RAG prompts and vector indexes with software engineering rigor.", fill=(100, 116, 139), font=f_footer)
    d2.text((W - 270, H - 65), "Next: Faithfulness ->", fill=(167, 139, 250), font=f_pill)
    s2.save(os.path.join(output_slides_dir, "slide_2.png"))
    slides.append(s2)

    # ==========================================
    # SLIDE 3: FAITHFULNESS & NUMERIC ANCHOR VETO
    # ==========================================
    s3 = Image.new("RGB", (W, H), (11, 17, 32))
    d3 = ImageDraw.Draw(s3)
    d3.rounded_rectangle((60, 50, 320, 80), radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
    d3.text((75, 57), "PILLAR 02: HALLUCINATION DEFENSE", fill=(167, 139, 250), font=f_badge)
    d3.text((W - 160, 57), "Slide 3 of 8", fill=(148, 163, 184), font=f_badge)

    d3.text((60, 100), "Catching Subtle Numeric & Polarity Hallucinations", fill=(248, 250, 252), font=f_title)
    d3.text((60, 142), "Why naive embedding similarity fails on financial, SLA, and clinical RAG responses.", fill=(148, 163, 184), font=f_sub)

    d3.rounded_rectangle((60, 195, W - 60, 770), radius=14, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    d3.rounded_rectangle((60, 195, W - 60, 255), radius=14, fill=(30, 41, 59))
    d3.text((85, 215), "REAL HALLUCINATION TRAP TRACE", fill=(248, 250, 252), font=f_card_title)
    d3.rounded_rectangle((805, 214, 995, 240), radius=6, fill=(69, 10, 10))
    d3.text((820, 220), "FAITHFULNESS: 0.00", fill=(248, 113, 113), font=f_badge)

    d3.text((85, 275), "RETRIEVED CHUNK [0]:", fill=(56, 189, 248), font=f_badge)
    d3.rounded_rectangle((85, 300, W - 85, 365), radius=8, fill=(11, 17, 32), outline=(30, 41, 59))
    d3.text((105, 320), '"Tier-1 Enterprise Cloud guarantees 99.95% monthly uptime with a 10% service credit."', fill=(203, 213, 225), font=f_sub)

    d3.text((85, 385), "ACTUAL LLM OUTPUT (NAIVE EMBEDDING SIMILARITY = 0.91):", fill=(248, 113, 113), font=f_badge)
    d3.rounded_rectangle((85, 410, W - 85, 475), radius=8, fill=(69, 10, 10), outline=(239, 68, 68))
    d3.text((105, 430), '"Tier-1 Enterprise guarantees 99.99% uptime and pays a $500 compensation bonus."', fill=(254, 202, 202), font=f_sub)

    d3.text((85, 500), "OUR EVALUATOR VERDICT:", fill=(52, 211, 153), font=f_badge)
    d3.rounded_rectangle((85, 525, W - 85, 740), radius=10, fill=(17, 24, 39), outline=(139, 92, 246))
    verdict_lines = [
        ("1. Extracted Chunk Anchors:", "{'99.95', '10'}", (56, 189, 248)),
        ("2. Extracted Output Anchors:", "{'99.99', '500'}", (248, 113, 113)),
        ("3. Missing Numeric Veto:", "{'99.99', '500'} NOT IN CONTEXT -> is_supported = False", (248, 113, 113)),
        ("4. Root-Cause Diagnosis:", "Generator Hallucination (Safe abstention also recognized!)", (192, 132, 252)),
    ]
    for idx, (lbl, val, col) in enumerate(verdict_lines):
        vy = 548 + idx * 45
        d3.text((105, vy), lbl, fill=(226, 232, 240), font=f_pill)
        d3.text((380, vy), val, fill=col, font=f_mono)

    d3.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d3.text((60, H - 65), "Combines negation polarity checks + numeric anchor vetoes + optional Gemini 2.0 Judge.", fill=(100, 116, 139), font=f_footer)
    d3.text((W - 270, H - 65), "Next: Recall & Precision ->", fill=(167, 139, 250), font=f_pill)
    s3.save(os.path.join(output_slides_dir, "slide_3.png"))
    slides.append(s3)

    # ==========================================
    # SLIDE 4: CONTEXT RECALL & PRECISION@K
    # ==========================================
    s4 = Image.new("RGB", (W, H), (11, 17, 32))
    d4 = ImageDraw.Draw(s4)
    d4.rounded_rectangle((60, 50, 320, 80), radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
    d4.text((75, 57), "PILLAR 03: RETRIEVER METRICS", fill=(167, 139, 250), font=f_badge)
    d4.text((W - 160, 57), "Slide 4 of 8", fill=(148, 163, 184), font=f_badge)

    d4.text((60, 100), "5 Core RAG Metrics Evaluated Simultaneously", fill=(248, 250, 252), font=f_title)
    d4.text((60, 142), "Full observability across both the Vector Retriever and the Generator LLM.", fill=(148, 163, 184), font=f_sub)

    metrics_cards = [
        ("FAITHFUL", "Faithfulness (0.0 - 1.0)", "Fraction of atomic output statements fully entailed by retrieved chunks.", (16, 185, 129)),
        ("HALLUC.", "Hallucination Rate (0.0 - 1.0)", "1.0 minus Faithfulness, plus explicit list of fabricated unsupported claims.", (239, 68, 68)),
        ("RECALL", "Context Recall (0.0 - 1.0)", "Percentage of expected ground-truth facts actually fetched by the retriever.", (56, 189, 248)),
        ("PREC@K", "Context Precision@K (MAP@K)", "Rewards retrievers placing relevant chunks at rank #1 vs buried under noise.", (245, 158, 11)),
        ("RELEVANCE", "Answer Relevance (0.0 - 1.0)", "Measures intent alignment between user question and generated answer.", (168, 85, 247)),
    ]

    for idx, (mtag, mtitle, mdesc, mcol) in enumerate(metrics_cards):
        my = 190 + idx * 128
        d4.rounded_rectangle((60, my, W - 60, my + 110), radius=12, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
        t_box = f_badge.getbbox(mtag)
        bw = (t_box[2] - t_box[0]) + 28
        d4.rounded_rectangle((78, my + 16, 78 + bw, my + 44), radius=6, fill=(30, 41, 59), outline=mcol)
        d4.text((92, my + 22), mtag, fill=mcol, font=f_badge)
        d4.text((78 + bw + 18, my + 18), mtitle, fill=(248, 250, 252), font=f_card_title)
        d4.text((78, my + 60), mdesc, fill=(148, 163, 184), font=f_sub)

    d4.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d4.text((60, H - 65), "Weighted composite score (0-100) summarizes overall RAG pipeline health.", fill=(100, 116, 139), font=f_footer)
    d4.text((W - 270, H - 65), "Next: Diagnosis Tree ->", fill=(167, 139, 250), font=f_pill)
    s4.save(os.path.join(output_slides_dir, "slide_4.png"))
    slides.append(s4)

    # ==========================================
    # SLIDE 5: ROOT-CAUSE FAILURE DIAGNOSIS
    # ==========================================
    s5 = Image.new("RGB", (W, H), (11, 17, 32))
    d5 = ImageDraw.Draw(s5)
    d5.rounded_rectangle((60, 50, 320, 80), radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
    d5.text((75, 57), "PILLAR 04: ROOT-CAUSE TRIAGE", fill=(167, 139, 250), font=f_badge)
    d5.text((W - 160, 57), "Slide 5 of 8", fill=(148, 163, 184), font=f_badge)

    d5.text((60, 100), "Automated Root-Cause Diagnosis Matrix", fill=(248, 250, 252), font=f_title)
    d5.text((60, 142), "Don't guess which layer broke—pinpoint Retriever vs. Reranker vs. Generator.", fill=(148, 163, 184), font=f_sub)

    diag_rows = [
        ("LOW FAITHFULNESS", "Generator Hallucination", "Fix: Tighten system prompt grounding rules, lower temperature, or add NLI verifier.", (239, 68, 68)),
        ("LOW CONTEXT RECALL", "Retriever Coverage Miss", "Fix: Tune chunk size/overlap, switch to hybrid BM25 + dense embeddings, increase Top-K.", (56, 189, 248)),
        ("LOW PRECISION@K", "Retrieval Ranking Noise", "Fix: Insert cross-encoder reranker (BGE-reranker / Cohere) before LLM context window.", (245, 158, 11)),
        ("LOW RELEVANCE", "Off-Topic Generation", "Fix: Check query rewriting step and enforce strict question-intent alignment.", (168, 85, 247)),
    ]

    for idx, (cond, diag, fix, col) in enumerate(diag_rows):
        ry = 200 + idx * 145
        d5.rounded_rectangle((60, ry, W - 60, ry + 125), radius=12, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
        t_box = f_badge.getbbox(cond)
        bw = (t_box[2] - t_box[0]) + 26
        d5.rounded_rectangle((80, ry + 16, 80 + bw, ry + 42), radius=6, fill=(30, 41, 59), outline=col)
        d5.text((93, ry + 21), cond, fill=col, font=f_badge)
        d5.text((80 + bw + 18, ry + 17), diag, fill=(248, 250, 252), font=f_card_title)
        draw_wrapped_text(d5, fix, f_sub, (203, 213, 225), 80, ry + 58, W - 160, line_spacing=4)

    d5.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d5.text((60, H - 65), "Every failed assertion emits exact failing thresholds and corrective recommendations.", fill=(100, 116, 139), font=f_footer)
    d5.text((W - 270, H - 65), "Next: Pytest SDK ->", fill=(167, 139, 250), font=f_pill)
    s5.save(os.path.join(output_slides_dir, "slide_5.png"))
    slides.append(s5)

    # ==========================================
    # SLIDE 6: PYTEST-STYLE ASSERTION SDK
    # ==========================================
    s6 = Image.new("RGB", (W, H), (11, 17, 32))
    d6 = ImageDraw.Draw(s6)
    d6.rounded_rectangle((60, 50, 310, 80), radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
    d6.text((75, 57), "PILLAR 05: PYTEST CI SDK", fill=(167, 139, 250), font=f_badge)
    d6.text((W - 160, 57), "Slide 6 of 8", fill=(148, 163, 184), font=f_badge)

    d6.text((60, 100), "Pytest-Style Testing for LLM Applications", fill=(248, 250, 252), font=f_title)
    d6.text((60, 142), "Block hallucinating PRs directly inside GitHub Actions using assert_rag_test(...).", fill=(148, 163, 184), font=f_sub)

    # Code Editor Box
    d6.rounded_rectangle((60, 195, W - 60, 560), radius=14, fill=(11, 17, 32), outline=(139, 92, 246), width=2)
    d6.rounded_rectangle((60, 195, W - 60, 242), radius=14, fill=(30, 41, 59))
    d6.text((85, 208), "tests/test_rag_pipeline.py", fill=(226, 232, 240), font=f_mono)

    code_lines = [
        ("from app.eval_sdk import assert_rag_test, EvalCase, EvalThresholds", (192, 132, 252)),
        ("", (200, 200, 200)),
        ("def test_fintech_refund_grounding():", (56, 189, 248)),
        ("    case = EvalCase(", (226, 232, 240)),
        ('        question="What is the enterprise refund window?",', (110, 231, 183)),
        ('        retrieved_contexts=["Enterprise plans offer a 14-day full refund."],', (110, 231, 183)),
        ('        actual_output="Enterprise subscriptions include a 14-day refund.",', (110, 231, 183)),
        ('        expected_output="14-day full refund window."', (110, 231, 183)),
        ("    )", (226, 232, 240)),
        ("    assert_rag_test(case, thresholds=EvalThresholds(min_faithfulness=0.80))", (251, 191, 36)),
    ]
    for idx, (cline, ccol) in enumerate(code_lines):
        d6.text((85, 265 + idx * 27), cline, fill=ccol, font=f_mono_sm)

    # Sample Pytest Failure Box
    d6.rounded_rectangle((60, 585, W - 60, 775), radius=14, fill=(69, 10, 10), outline=(239, 68, 68), width=2)
    d6.text((85, 608), "SAMPLE CI FAILURE DIAGNOSTIC OUTPUT:", fill=(248, 113, 113), font=f_badge)
    d6.text((85, 640), "AssertionError: RAG Eval FAILED [rag_hallucinated_penalty]\nDiagnosis: Generator Hallucination\nMetrics: {'faithfulness': 0.0, 'hallucination_rate': 1.0, 'context_recall': 1.0}\nUnsupported Claims: ['Guarantees 99.99% uptime and pays $1000 penalty']", fill=(254, 202, 202), font=f_mono_sm, spacing=6)

    d6.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d6.text((60, H - 65), "10/10 automated unit and integration tests passing on Ubuntu CI.", fill=(100, 116, 139), font=f_footer)
    d6.text((W - 270, H - 65), "Next: Scorecard UI ->", fill=(167, 139, 250), font=f_pill)
    s6.save(os.path.join(output_slides_dir, "slide_6.png"))
    slides.append(s6)

    # ==========================================
    # SLIDE 7: INTERACTIVE SCORECARD PLAYGROUND
    # ==========================================
    s7 = Image.new("RGB", (W, H), (11, 17, 32))
    d7 = ImageDraw.Draw(s7)
    d7.rounded_rectangle((60, 50, 310, 80), radius=6, fill=(30, 41, 59), outline=(51, 65, 85))
    d7.text((75, 57), "PILLAR 06: SCORECARD UI", fill=(167, 139, 250), font=f_badge)
    d7.text((W - 160, 57), "Slide 7 of 8", fill=(148, 163, 184), font=f_badge)

    d7.text((60, 100), "Interactive RAG Evaluation Scorecard UI", fill=(248, 250, 252), font=f_title)
    d7.text((60, 142), "Test single RAG traces, tune CI gate thresholds, or execute 6-case benchmarks live.", fill=(148, 163, 184), font=f_sub)

    ui_cards = [
        ("01", "Single RAG Trace Lab + 6 Real Presets", "Test Grounded Pass, Numeric Hallucination Trap, Retriever Miss, Ranking Noise & Abstention.", (139, 92, 246)),
        ("02", "Claim-Level NLI Grounding Highlighter", "Renders every generated sentence in Emerald (Grounded) vs Rose (Hallucinated) with chunk index.", (16, 185, 129)),
        ("03", "6-Case Regression Suite Runner", "Simulates full CI/CD pass/fail regression table with aggregate metric gauges.", (56, 189, 248)),
        ("04", "Live Threshold Sliders & Pytest Export", "Adjust gate bars in real time and copy generated Python assert_rag_test(...) code.", (245, 158, 11)),
    ]

    for idx, (unum, utitle, udesc, uaccent) in enumerate(ui_cards):
        uy = 195 + idx * 140
        d7.rounded_rectangle((60, uy, W - 60, uy + 120), radius=12, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
        d7.rounded_rectangle((78, uy + 14, 118, uy + 42), radius=6, fill=(30, 41, 59), outline=uaccent)
        d7.text((88, uy + 19), unum, fill=uaccent, font=f_badge)
        d7.text((130, uy + 16), utitle, fill=(248, 250, 252), font=f_card_title)
        draw_wrapped_text(d7, udesc, f_sub, (148, 163, 184), 78, uy + 50, W - 156, line_spacing=4)

    d7.rounded_rectangle((60, 780, W - 60, 860), radius=12, fill=(17, 24, 39), outline=(139, 92, 246))
    d7.text((85, 800), "PAIRS DIRECTLY WITH PROJECT 1 (PDF CHATBOT RAG)", fill=(192, 132, 252), font=f_badge)
    d7.text((85, 825), "Evaluate real multi-chunk retrieval traces exported from any LangChain or LlamaIndex RAG pipeline.", fill=(226, 232, 240), font=f_sub)

    d7.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d7.text((60, H - 65), "Repository: github.com/jayshreeganesh/rag-eval-suite", fill=(100, 116, 139), font=f_footer)
    d7.text((W - 270, H - 65), "Next: Architecture ->", fill=(167, 139, 250), font=f_pill)
    s7.save(os.path.join(output_slides_dir, "slide_7.png"))
    slides.append(s7)

    # ==========================================
    # SLIDE 8: ARCHITECTURE & LINKS (CTA)
    # ==========================================
    s8 = Image.new("RGB", (W, H), (11, 17, 32))
    d8 = ImageDraw.Draw(s8)
    d8.rounded_rectangle((60, 50, 360, 84), radius=8, fill=(30, 41, 59), outline=(51, 65, 85))
    d8.text((75, 59), "ARCHITECTURE & PRODUCTION STACK", fill=(167, 139, 250), font=f_badge)
    d8.text((W - 160, 59), "Slide 8 of 8", fill=(148, 163, 184), font=f_badge)

    d8.text((60, 105), "Full-Stack AI Evaluation Architecture", fill=(248, 250, 252), font=f_hero)
    d8.text((60, 168), "Lightweight CI/CD testing engine built for deterministic & hybrid LLM verification.", fill=(148, 163, 184), font=f_sub)

    d8.rounded_rectangle((60, 215, W - 60, 385), radius=14, fill=(15, 23, 42), outline=(51, 65, 85), width=2)
    d8.text((85, 235), "EVALUATION & CI PIPELINE", fill=(167, 139, 250), font=f_badge)
    steps = [
        ("RAG Trace", "Query, Chunks,\nOutput, Truth"),
        ("Claim Split", "Atomic Facts &\nNumeric Anchors"),
        ("NLI + Judge", "Entailment + Optional\nGemini Judge"),
        ("5 Metrics", "Faithful, Recall,\nPrec@K, Rel"),
        ("Pytest Gate", "PASS / FAIL +\nRoot Diagnosis")
    ]
    step_w = 165
    for idx, (stitle, ssub) in enumerate(steps):
        sx = 85 + idx * (step_w + 22)
        d8.rounded_rectangle((sx, 265, sx + step_w, 360), radius=10, fill=(30, 41, 59), outline=(139, 92, 246) if idx==4 else (51, 65, 85))
        d8.text((sx + 10, 280), stitle, fill=(248, 250, 252), font=f_pill)
        d8.text((sx + 10, 310), ssub, fill=(148, 163, 184), font=f_pill_sub, spacing=3)
        if idx < len(steps) - 1:
            d8.text((sx + step_w + 6, 305), "->", fill=(167, 139, 250), font=f_pill)

    d8.rounded_rectangle((60, 415, W - 60, 795), radius=16, fill=(17, 24, 39), outline=(139, 92, 246), width=2)
    d8.text((90, 440), "EXPLORE THE PROJECT & SOURCE CODE", fill=(167, 139, 250), font=f_badge)

    links = [
        ("GitHub Repository (Pytest SDK + FastAPI)", "https://github.com/jayshreeganesh/rag-eval-suite", "Complete source code, Pytest eval SDK, 10/10 passing tests, Dockerfile & README."),
        ("Interactive RAG Scorecard Playground", "https://rag-eval-suite.onrender.com/", "Run live 6-case regressions, inspect NLI claim verdicts & tune threshold gates."),
        ("Swagger OpenAPI Documentation", "https://rag-eval-suite.onrender.com/docs", "REST API schemas for /evaluate, /evaluate/suite & /evaluate/preset-suite.")
    ]

    for idx, (ltitle, lurl, ldesc) in enumerate(links):
        ly = 475 + idx * 98
        d8.rounded_rectangle((85, ly, W - 85, ly + 85), radius=10, fill=(15, 23, 42), outline=(51, 65, 85))
        d8.text((105, ly + 14), ltitle, fill=(248, 250, 252), font=f_pill)
        d8.text((105, ly + 38), lurl, fill=(56, 189, 248), font=f_mono)
        d8.text((105, ly + 60), ldesc, fill=(148, 163, 184), font=f_pill_sub)

    d8.text((60, 825), "How does your team test RAG pipelines before production deploys? Let's discuss!", fill=(226, 232, 240), font=f_sub)

    d8.line((60, H - 90, W - 60, H - 90), fill=(30, 41, 59), width=1)
    d8.text((60, H - 65), "AI Engineering Portfolio • Project 7 • FastAPI + Pytest SDK + Gemini Hybrid Judge", fill=(100, 116, 139), font=f_footer)
    d8.text((W - 300, H - 65), "Follow & Connect on LinkedIn", fill=(167, 139, 250), font=f_pill)
    s8.save(os.path.join(output_slides_dir, "slide_8.png"))
    slides.append(s8)

    first_slide = slides[0]
    first_slide.save(output_pdf, "PDF", resolution=150.0, save_all=True, append_images=slides[1:])
    print(f"SUCCESS: Generated {len(slides)} slides into {output_pdf}")


if __name__ == "__main__":
    create_carousel()
