| Modèle | Runs | A11y | Sécu | Green | **Rappel** | Constats/run (non mappés) | JSON cassé | Temps moyen / audit 3 axes |
|---|---|---|---|---|---|---|---|---|
| claude | 3 | 100% | 100% | 100% | **100%** | 21.1 (3.7) | 0/9 | 1.4 min  |
| ornith:9b | 3 | 96% | 97% | 100% | **98%** | 18.9 (3.2) | 1/9 | 8.3 min  |
| codex | 3 | 100% | 92% | 100% | **97%** | 15.8 (1.3) | 0/9 | 2.1 min  |
| qwen3.5:9b | 3 | 93% | 92% | 100% | **94%** | 16.9 (2.4) | 0/9 | 8.6 min  |
| qwen3.5:4b | 3 | 78% | 94% | 81% | **86%** | 14.7 (1.9) | 2/9 | 2.1 min  |
| abliterant/qwen3.5-rana:9b | 2 | 83% | 83% | 67% | **78%** | 11.2 (0.0) | 0/6 | 5.1 min  |
| mimo-v2.6:9b | 1 | 0% | 100% | 100% | **54%** | 11.8 (2.2) | 2/4 | 32.3 min accessibility:timeout |

- abliterant/qwen3.5-rana:9b rate : a-heading(2/2), g-nested-loop(2/2), a-label(1/2), g-heavy-libs(1/2), g-polling(1/2), g-bloated-deps(1/2), g-innerhtml-loop(1/2), s-hardcoded(1/2), s-dotenv(1/2), s-xss(1/2), s-deps(1/2)
- claude rate : rien
- codex rate : s-debug(3/3)
- mimo-v2.6:9b rate : a-lang(2/1), a-title(2/1), a-heading(2/1), a-img-alt(2/1), a-div-button(2/1), a-label(2/1), a-contrast(2/1), a-focus(2/1), a-autoplay(2/1)
- ornith:9b rate : a-autoplay(1/3), s-dotenv(1/3)
- qwen3.5:4b rate : a-title(2/3), a-heading(2/3), g-fonts(2/3), a-div-button(1/3), a-focus(1/3), g-nested-loop(1/3), g-innerhtml-loop(1/3), g-video(1/3), s-stripe(1/3), s-deps(1/3)
- qwen3.5:9b rate : s-xss(2/3), a-title(1/3), a-heading(1/3), s-stripe(1/3)
