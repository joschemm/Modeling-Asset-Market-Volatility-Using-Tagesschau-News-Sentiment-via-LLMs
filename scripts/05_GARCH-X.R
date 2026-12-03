#install.packages("rugarch")  # uncomment and run once if not installed
# install.packages("zoo")       # for date handling

library(rugarch)
library(zoo)

dax <- read.csv("/Users/johannes/Documents/Master Economics /2. Semester/Applied Econometrics/Coding for Econometrics/dax_with_sentiment.csv", stringsAsFactors = FALSE)

# check it loaded correctly
head(dax)
str(dax)

dax$date <- as.Date(dax$Date)

colnames(dax)

# sort by date just in case
dax <- dax[order(dax$Date), ]

log_returns <- dax$log_return * 100
Sentiment_Score <- dax$Sentiment_Score

summary(Sentiment_Score)
sum(is.na(Sentiment_Score))

summary(dax$Sentiment_Score)
sd(dax$Sentiment_Score)

length(log_returns)
nrow(as.matrix(dax$Sentiment_Score))

spec <- ugarchspec(
  variance.model = list(
    model = "sGARCH",
    garchOrder = c(1, 1),
    external.regressors = as.matrix(Sentiment_Score)
  ),
  mean.model = list(armaOrder = c(0, 0), include.mean = TRUE),
  distribution.model = "std"   # Student's t, same as in the Python model
)

fit <- ugarchfit(spec = spec, data = log_returns)

show(fit)

# extract just the coefficient table
coef(fit)
fit@fit$matcoef

# vxreg1 row = sentiment effect
# columns are: estimate, std error, t value, p value

sink("garch_x_summary.txt")
show(fit)
sink()

fit@fit$convergence


# or save the coefficient table as csv
write.csv(fit@fit$matcoef, "garch_x_coefficients.csv")

spec@model$pars


fit3 <- ugarchfit(spec = spec, data = log_returns)
show(fit3)


ext_reg <- matrix(dax$Sentiment_Score, ncol = 1)

spec_clean <- ugarchspec(
  variance.model = list(
    model = "sGARCH",
    garchOrder = c(1, 1),
    external.regressors = ext_reg
  ),
  mean.model = list(armaOrder = c(0, 0), include.mean = TRUE),
  distribution.model = "std"
)

fit_clean <- ugarchfit(spec = spec_clean, data = log_returns)
show(fit_clean)

spec_base <- ugarchspec(
  variance.model = list(
    model = "sGARCH",
    garchOrder = c(1, 1)
    # no external.regressors here
  ),
  mean.model = list(armaOrder = c(0, 0), include.mean = TRUE),
  distribution.model = "std"
)

fit_base <- ugarchfit(spec = spec_base, data = log_returns)
show(fit_base)