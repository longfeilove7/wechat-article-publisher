# AI Article Quality Checklist

## Pre-Publication Checklist (MANDATORY)

### 1. Topic Verification
- [ ] Read the curriculum file (`~/Documents/Hermes/ai-learning-curriculum.md`)
- [ ] Verify the article topic matches the curriculum entry for this day
- [ ] **Pitfall**: LLMs (especially free/qwen) frequently generate WRONG topics. Example: Day07 evening should be "第一周复盘+自测题" but qwen generated "AI五感实战" (a coding project)
- [ ] **Pitfall**: LLMs skip ahead in numbering. Verify day number matches calendar date

### 2. Article Numbering
- [ ] Count from existing files on disk, NOT from formula
- [ ] Formula `DayXX morning = 2*XX-1` only works if every day has both morning+evening
- [ ] Missing articles (Day04 evening, Day05 morning) break the formula
- [ ] **Pitfall**: LLMs trust their own calculation instead of reading files. ALWAYS verify against disk.

### 3. Day-Date Alignment
- [ ] Course start date: May 18, 2026 = Day01
- [ ] Today's date → Day number: `(today - start_date).days + 1`
- [ ] If day number doesn't match `current_day` in state file, STOP and fix numbering first
- [ ] See `references/day-numbering-fix-playbook.md`

### 4. Code Quality (for practice/tutorial articles)
- [ ] No hardcoded return values pretending to be model output
- [ ] No non-existent APIs (e.g., `AutoModelForCausalLM.from_pretrained("openai/gpt-4o-mini")`)
- [ ] No CPU-heavy models without warning (Stable Diffusion on CPU = 30min+)
- [ ] No fake implementations (CLIP does NOT generate image descriptions)
- [ ] All imports are real, installable packages
- [ ] Runtime estimates are realistic (install PyTorch alone = 30min+)

### 5. Audience Level
- [ ] 零基础 = ONE concept per article, not multi-model systems
- [ ] No prerequisite knowledge assumed
- [ ] Technical terms explained in plain language
- [ ] Practice articles: step-by-step, reproducible on a laptop

### 6. Content Quality
- [ ] No "教科书式" writing (definition→pros→cons pattern)
- [ ] First-person perspective, conversational tone
- [ ] Analogies and real-world examples
- [ ] Actionable takeaways

## Known Bad Outputs (qwen/free models)
| Issue | Example |
|-------|---------|
| Wrong topic entirely | Day07晚课=复盘+自测题, qwen wrote "五感实战编码项目" |
| Fake code | CLIP used for image captioning (it does matching, not captioning) |
| Non-existent model API | `from_pretrained("openai/gpt-4o-mini")` - not open source |
| Unrealistic runtime | "10-15 minutes" for 4 heavy AI models |
| Outdated tools | Recommending Coqui TTS (company shut down 2023) |
