# Evening Course Strategy: Avoiding Morning/Evening Overlap

## Problem

When morning and evening courses share the same curriculum topic (e.g. Day08 both cover "提示词入门"), the evening article risks being repetitive if written from the same conceptual angle.

## Strategy

The evening course should ALWAYS take a **practical/hands-on angle**, even when the topic is identical:

| Morning (概念型) | Evening (实战型) |
|---|---|
| What and Why | How to do it |
| Frameworks, principles, mindset | Step-by-step exercises |
| "AI is a thinking partner" | "3 exercises: write a prompt, compare before/after" |
| Definitions and theory | Actionable patterns, templates |

### Concrete approaches for evening articles on repeated topics:
1. **Before/after exercise**: Show a bad prompt → rewrite it → compare outputs
2. **Cross-domain application**: Apply the same concept to a different field (e.g. prompt technique applied to medicine/finance/daily life)
3. **Task decomposition drill**: Take one complex real-world task and break it into multi-round prompts
4. **Template collection**: Turn the morning's theory into 5 ready-to-use prompt patterns

## Curriculum vs. Preview Conflict

**Problem**: Morning articles often include 下篇预告 that names the evening topic, but the preview text may not match the actual curriculum outline (due to the morning article being generated before evening, or topic renumbering).

**Rule**: ALWAYS follow the curriculum outline (`课程大纲`) for the evening topic title, NOT the morning article's 下篇预告 text. The curriculum is the source of truth.

If the morning preview already committed to a specific evening topic that differs from the curriculum:
1. Use the curriculum topic as the title (for consistency with the series)
2. Incorporate the morning preview's angle into the evening content body if appropriate
3. Update the morning article's 下篇预告 to match (if possible) or note the discrepancy

## Validation Checklist

Before publishing an evening article on a repeated topic:
- [ ] Search existing articles for the topic keyword to detect overlap
- [ ] Confirm the evening article angle is distinctly practical (not just re-explaining concepts)
- [ ] Verify the title matches the curriculum outline exactly
- [ ] Check that the 上篇回顾 section summarizes the morning's key points (not repeating them)

## Evening Article Structure Pattern (validated 2026-06-12)

When morning covers theory/tools and evening covers practice, use this structure:

1. **上篇回顾**: 3 key points from morning (brief, ~3 lines)
2. **实操一**: Basic hands-on exercise with step-by-step instructions
3. **实操二**: Intermediate technique with workflow diagram or comparison table
4. **实操三**: Advanced technique or alternative approach
5. **实操四**: Complete project combining multiple skills (with planning table)
6. **实操五**: Open-source/local deployment option (for users who want to go deeper)
7. **今日总结**: 3 key takeaways
8. **今日行动项**: 3 tasks ranging from easy to medium
9. **📖 地铁深读**: Deeper technical explanation related to the topic
10. **下篇预告**: Next morning + next evening topics

**Key principles**:
- Each 实操 section should be self-contained (user can skip to any section)
- Include ready-to-use templates/prompts users can copy-paste
- Compare tools/approaches in tables when relevant
- The project (实操四) should be completable in one sitting (~30 min)
- Open-source option (实操五) should include actual install commands and code
- Evening articles target ~2500 words (shorter than morning's ~3000 since code blocks take less prose)
