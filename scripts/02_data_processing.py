import pandas as pd
import numpy as np 
import matplotlib.pyplot as plt
import seaborn as sns
import yfinance as yf
import openpyxl

pd.set_option('display.max_colwidth', None)

tagesschau_1 = pd.read_csv("tagesschau_2020-2025.csv")
tagesschau_2 = pd.read_csv("tagesschau_2025_06-12.csv")
tagesschau_3 = pd.read_csv("tagesschau.csv")

tagesschau_1.head()
tagesschau_2.tail()

tagesschau = pd.concat([tagesschau_1, tagesschau_2, tagesschau_3], ignore_index = True)
tagesschau.to_csv("tagesschau_unfiltered.csv")
tagesschau.head()
tagesschau.tail()
tagesschau.shape



print(len(tagesschau) - len(tagesschau.drop_duplicates())) #Over 200 duplicates, probably from concatenating
tagesschau = tagesschau.drop_duplicates()

tagesschau.index = pd.to_datetime(tagesschau["date"], format='%d.%m.%Y • %H:%M Uhr')
len_permonth= tagesschau.groupby(pd.Grouper(freq='M')).size()

tagesschau = tagesschau.sort_index()
tagesschau.head()
tagesschau.tail()
tagesschau = tagesschau.reset_index(drop=True)

na = tagesschau[tagesschau.isna().any(axis = 1)]
print(na["url"])    #Over 600 rows containing nas here 

#I will manually check the articles, edit or delete the rows 
# rows will be deletd if the article is an mdr or similiar article 
exclude = ["mdr.de", "rbb24.de", "wdr.de", "br.de", "audiothek.de", "auswaertiges-amt.de", "ndr.de"]
tagesschau = tagesschau[~tagesschau["url"].str.contains("|".join(exclude))]
na = tagesschau[tagesschau.isna().any(axis = 1)]
print(na["url"])    #Now only 197 rows to check

#Dropping articles that only contain shorttexts 
# tagesschau = tagesschau[~(tagesschau["shorttext"].notna() & tagesschau["article"].isna())]

#Dropping articles that contain no shorttext
tagesschau = tagesschau[tagesschau["shorttext"].notna()]

na = tagesschau[tagesschau.isna().any(axis = 1)]
print(len(na))

print(len(tagesschau[(tagesschau["shorttext"].notna() & tagesschau["article"].isna())])) #195 rows have a shorttext, but no article. We will keep these

print(na["date"].isna().sum()) #Now only 2 rows to check (195 + 2 = 197)
print(tagesschau[tagesschau["date"].isna()]) #The last two rows 42300, 42301) 

print(tagesschau.loc[42300])
tagesschau["date"].loc[42300] = "04.01.2024 • 05:22 Uhr" #Adding it manually
print(tagesschau.loc[42301])
tagesschau["date"].loc[42301] = "12.11.2025 • 12:00 Uhr" #Adding it manually

na = tagesschau[tagesschau.isna().any(axis = 1)]
na_2 = na.drop(columns=["article"])
na_2 = na_2.isna().sum()
print(na_2) #Only article NAs, but they have shorttexts 

tagesschau.index = pd.to_datetime(tagesschau["date"], format='%d.%m.%Y • %H:%M Uhr') #setting pd datetime index
len_permonth= tagesschau.groupby(pd.Grouper(freq='ME')).size() #group per month and size for interest 

tagesschau = tagesschau.sort_index() #making sure everything is sorted by date 
tagesschau.head() # Seeing a duplicate 
print(f'We have to get rid off additional {len(tagesschau) - len(tagesschau.drop_duplicates(subset=["url"]))} observations')
tagesschau = tagesschau.drop_duplicates(subset=["url"]) #Identifying duplicates by url 
tagesschau.head() #Note the first two are not duplicates (297,257)


plt.hist(len_permonth)
plt.show(block=False)
plt.close()

plt.plot(len_permonth.index, len_permonth.values)
plt.title("Number of Tagesschau Articles per Month")
plt.xlabel("Month")
plt.ylabel("Number of Articles")
plt.tight_layout()
plt.show(block=False)
plt.close()

print(tagesschau.index)

dax = yf.download("^GDAXI", start="2020-01-01", end="2025-12-31")
dax["log_return"] = np.log(dax["Close"] / dax["Close"].shift(1))

print(dax.isna().sum().sum())
dax.head()
dax = dax.dropna() #One Oberservation is lost here -> 2020-01-02, not the first as this is a piblic holdiay 
dax.head(1)

#Na's left? 
print(dax.isna().sum()) # Free to go

dax_trading_days = set(dax.index.date)
is_trading_day = pd.Series(tagesschau.index.date).isin(dax_trading_days).values

hour = tagesschau.index.hour
minute = tagesschau.index.minute
is_market_closed = (hour < 9) | (hour > 17) | ((hour == 17) & (minute >= 30))

tagesschau_closed = ~is_trading_day | (is_trading_day & is_market_closed) #~trading day = holidays, weekends, etc. OR trading day but only in the closed hours 

print(len(tagesschau))
tagesschau_filtered = tagesschau[tagesschau_closed] #Only the tagesschau articles published within market closure
print(f"Rows remaining: {len(tagesschau_filtered)}")
print(f"Rows lost: {len(tagesschau) - len(tagesschau_filtered)}")

tagesschau_filtered.head()
print(tagesschau_filtered.loc["2020-01-05" : "2020-01-07"]) #Checking manually the dates 

print(dax.query('"2020-01-05" <= Date <= "2020-01-07"'))

len_permonth_2 = tagesschau_filtered.groupby(pd.Grouper(freq='M')).size()

plt.plot(len_permonth_2)
plt.title("Average number of articles per month over time")
plt.xlabel("Date")
plt.ylabel("Number of articles")
plt.show(block = False)
plt.savefig("Number of articles over time.png")
plt.close() #Numbers are smaller but distribution didnt change

# Exploring the distributions 
tagesschau_filtered.columns
tagesschau_filtered_2020 = tagesschau_filtered.loc["2020-01-01" : "2020-12-31"]
avg_article_per_day = tagesschau_filtered_2020.groupby(pd.Grouper(freq='D')).size().mean()
print(avg_article_per_day) 

daily_counts = tagesschau_filtered.groupby(pd.Grouper(freq='D')).size()
avg_per_year = daily_counts.groupby(daily_counts.index.year).mean()

print(avg_per_year)

print(len(tagesschau.loc["2020-04-01" : "2020-04-30"]))

daily_counts_all = tagesschau.groupby(pd.Grouper(freq='D')).size()
avg_per_year_all = daily_counts_all.groupby(daily_counts_all.index.year).mean()
print(avg_per_year_all)

tagesschau_filtered.to_csv("tagesschau_filtered_with2020.csv")

tagesschau_filtered = tagesschau_filtered[tagesschau_filtered.index.year != 2020] #Excluding 2020, as discussed

tagesschau_filtered.head

tagesschau_filtered.to_csv("Tagesschau_filtered.csv")

print(len(tagesschau_filtered.between_time('09:00:00', '17:30:00')))

tagesschau_csv = tagesschau_filtered.loc["2021-01-01" : "2021-01-31"]

tagesschau_csv.to_csv("Tagesschau 2021-01.csv")
