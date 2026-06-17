# AI Learning Series - Technical Selection Policy

## Effective: 2026-05-20

User explicitly requested: "我倾向于使用开源的技术，所以以后的教程要倾向使用开源产品，特别是国外主流的开源产品"

### Priority Order (highest to lowest)

1. **International mainstream open source** (首选)
   - PyTorch, HuggingFace, LangChain, LlamaIndex
   - Stable Diffusion, Ollama, vLLM
   - AutoGPT, MetaGPT, CrewAI
   - Google Colab (free GPU), Kaggle
   - GitHub projects

2. **Note if requires VPN/科学上网**
   - Add: "此工具需要科学上网访问"
   - Still recommended as primary choice

3. **Domestic alternatives** (备选)
   - Baidu PaddlePaddle/EasyDL
   - Alibaba ModelScope
   - Tencent Cloud AI
   - Zhipu AI
   - Huawei ModelArts
   - Only mentioned as fallback, NOT as primary

### Lesson Learned (2026-05-20)

**Never do mechanical find-replace of platform names.** When switching from one platform to another (e.g., Google Teachable Machine → Baidu EasyDL), you MUST:
1. Verify the target platform is actually available
2. Understand the target platform's actual workflow
3. Completely rewrite the operation steps based on real UI/flow
4. If unsure about platform availability, ASK the user first

User's exact words: "你再胡乱写吗？百度的平台操作步骤跟谷歌的压根不一样"
