# Fact-check: zero-to-ai-04-machine-learning

Checked 2026-12-08. The visuals were checked against `explainer/html/templates/learn_line.js`. The default data has 8 points, which matches "आठ विद्यार्थी". The template starts at m=0 (a horizontal line), which matches "आडवी रेषा". The loss is MSE and the update is real gradient descent on the slope and intercept.

| Scene | Claim | Verdict | Evidence | Suggested Marathi fix |
|---|---|---|---|---|
| Rules / Child | ML learns from examples instead of hand-written rules | ✅ | | none |
| Data | 8 students, hours vs marks | ✅ | template default has 8 points | none |
| Guess | The first guess is a horizontal line | ✅ | template m=0, b=mean | none |
| Error | The errors are combined into one number called loss | ✅ (simplified; MSE squares them) | | none |
| Hill | Foggy-hill analogy for gradient descent | ✅ | standard analogy (Google ML crash course) | none |
| Descent | "रेषा थोडी फिरवली तर चूक कमी होते का? मग तिकडे थोडी फिरव." | ⚠️ | This describes trial and error. Gradient descent reads the slope directly, and the line also shifts (intercept), not only rotates | voiceover → "संगणक नेमकं तेच करतो. उतार सांगतो, रेषा कुठे फिरवली आणि सरकवली तर चूक कमी होईल. मग तिकडे थोडं पाऊल. पुन्हा पुन्हा. बघा, रेषा ठिपक्यांच्या जवळ येतेय. याला ग्रेडियंट डिसेंट म्हणतात." |
| Learned | "चूक जवळजवळ कमी झाली" | ⚠️ unclear Marathi (reads as "the error almost decreased") | Loss is minimised, not zero | "चूक खूप कमी झाली. आता ही रेषाच संगणकाचं शिकलेलं ज्ञान आहे. ..." (rest unchanged) |
| Test | Held-out test data | ✅ | train/validation/test sets | none |
| Overfit | Overfitting = memorising and failing on new data | ✅ | | none |

Verdict: PASS (0 ❌, 2 ⚠️). Both rewordings are recommended.

## Fixes applied
All ⚠️ items above applied in `factory/series/zero_to_ai.py`.
