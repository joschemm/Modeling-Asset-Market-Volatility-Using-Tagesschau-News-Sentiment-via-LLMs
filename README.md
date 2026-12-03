# Modeling-Asset-Market-Volatility-Using-Tagesschau-News-Sentiment-via-LLMs

I want to make clear that this project was never used for commercial reasons.

This project examines whether the sentiment of German news published while the market is closed contains information about volatility on the next DAX trading day. It combines a Tagesschau article dataset, large language model (LLM) sentiment classification, and time-series volatility models.

The main finding is **suggestive but not conclusive**: the sentiment-intensity coefficient is positive and marginally significant in the GARCH-X model, but the results are not strong enough to confirm that overnight Tagesschau sentiment is a reliable predictor of next-day DAX volatility.

Additionally, the auxiliary ARDL analysis does not show a robust sentiment effect. 



## What was done

1. **Collected and cleaned news articles.** Tagesschau archive articles were scraped and combined. Articles from other broadcasters and selected non-news content were removed. The final analysis keeps articles published during market closures: from 17:30 to 09:00 on trading days, plus news published on weekends and public holidays. The next available trading day is used as the relevant market day.
2. **Measured article sentiment.** A German-language LLM prompt classified each article as positive (1), neutral (0), or negative (-1). Article scores were averaged over each overnight period. The absolute value of that average was used as the sentiment-intensity measure, so larger values represent more extreme net sentiment in either direction. The number of articles was also considered as a control for news volume.
3. **Checked the sentiment classifier.** The LLM was compared with human labels in the unanimously annotated subset of the Financial PhraseBank dataset (2,262 English sentences).
4. **Modeled DAX volatility.** Daily DAX log returns were used to estimate a baseline GARCH(1,1) model. Sentiment intensity and article count were then examined using an ARDL regression on the estimated conditional variance and a GARCH(1,1)-X model that includes them directly in its variance equation.

The article archive initially contained around 42,000 records. The analysis excluded 2020 because article coverage was much lower in that year. The final sentiment-score summary reports 21,604 article scores; the main volatility models use 1,274 daily observations.

## Main results

| Analysis | Result | Interpretation |
| --- | --- | --- |
| LLM sentiment validation | 81.3% accuracy; Macro F1 = 0.78 | Useful, but imperfect classification. Machine Learning models like FinBERT scored higher reported scores. |
| Baseline GARCH(1,1) | \(\alpha_1 = 0.1657\), \(\beta_1 = 0.7697\); sum = 0.955 | Volatility is persistent. Residual diagnostics reported no remaining autocorrelation or ARCH effects. |
| GARCH(1,1)-X | Sentiment intensity coefficient = 0.241 (standard error 0.143; p = 0.0926). Article count is not significant. | The sentiment estimate is positive and significant only at the 10% level, not at the conventional 5% level. This is not enough to determine the sentiment score as a good predictor. |
| ARDL / OLS checks | The contemporaneous sentiment coefficient is small, negative, and not statistically significant. AIC selects an ARDL(4,2,0), where the second sentiment lag is positive and significant; BIC selects ARDL(4,0,0), which excludes sentiment. | The evidence changes with lag selection and does not provide a stable sentiment result. Article count is not significant. |

The main part of this project was made with python, but the GARCH-X model was carried out in R, as python had no package that could do this test. 

## The project currently contains:

- **There is no data folder** —  I regret to inform you that I cannot publish my data. I have omitted the underlying datasets because Yahoo Finance prohibits redistribution of its market data, and I do not have confirmed permission to republish the Tagesschau article text. To protect myself this github project is somehwat incomplete.
- `Figures and Tables` — the most important figures and tables from the results:
  - `fig_01_avg_sentiment_score_per_month_with_negative_values.png` — monthly average signed sentiment score over time.
  - `fig_02__article_topic_distribution.png` — distribution of articles across topics.
  - `fig_03_Distribution of the Sentiment score in absolute values.png` — distribution of sentiment intensity scores.
  - `fig_04_Distribution of the Sentiment score with negative values.png` — distribution of signed sentiment scores.
  - `fig_05_returns_vs_sentiment.png` — DAX returns and sentiment over time.
  - `fig_06_Conditional Variance and Sentiment Score.png` — estimated conditional variance and sentiment over time.
  - `fig_07_Human vs LLM Sentiment Distribution.png` — comparison of LLM classifications with the Financial PhraseBank human labels.
  - `fig_08_GARCH_X_results.png` — GARCH-X estimation results across model specifications.
- `scripts` — the actual code. Contains the following documents:
  - `01_The_webscraper.py` — collects article data from the Tagesschau archive.
  - `02_data_processing.py` — combines and filters article data and downloads DAX prices.
  - `03_sentiment_score_evaluation.ipynb` — evaluates sentiment classification against Financial PhraseBank labels.
  - `04_GARCH_ARDL.ipynb` — estimates GARCH and ARDL models and prepares the data used for the GARCH-X analysis.
  - `05_GARCH_X.R` — the GARCH-X analysis.
- `Paper.pdf` — the term paper describing the full method and results.

## Reproducibility

To reproduce the project, the reader needs to include its own API-key, to update the file paths and to extend the end time of the webscraper, which is currently only scraping 2020. This project does not publish any data, because of potential legal issues. So the reproducibility of this project is to some degree restricted.

The analysis uses Python packages including pandas, NumPy, matplotlib, seaborn, yfinance, openpyxl, BeautifulSoup, requests, `arch`, statsmodels, SciPy, and Stargazer. The sentiment-scoring notebook additionally uses the OpenAI Python client. 

See `Paper.pdf` for the detailed methodology, results, discussion, and references. Note, that I modified pages to cover private information. 
