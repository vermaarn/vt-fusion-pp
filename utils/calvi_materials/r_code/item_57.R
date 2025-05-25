# imports
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")


#
#
#
# # 100% Stacked Bar Chart
# ## Problem 1
# Q: Which of the following is true about the four brands of perfume in city Z? \
# A. The market share of brand D is on an increasing trend from 2011 to 2015. \
# B. In 2013, brand B had the largest market share among all four brands. * \
# C. The market share of brand A is higher in 2011 than in 2012. \
# D. None of the above.
#

set.seed(123)
x_years <- seq(from=2011, to=2015)
df_A <- data.frame(x=x_years, y=sort(sample(seq(from=500, to=1000, by=1), size=5, replace=TRUE)), Brand=rep(c("A"), 5))
df_B <- data.frame(x=x_years, y=sample(seq(from=500, to=2000, by=1), size=5, replace=TRUE), Brand=rep(c("B"), 5))
df_C <- data.frame(x=x_years, y=sort(sample(seq(from=500, to=3000, by=1), size=5, replace=TRUE)), Brand=rep(c("C"), 5))
df_D <- data.frame(x=x_years, y=sample(seq(from=500, to=3000, by=1), size=5, replace=TRUE), Brand=rep(c("D"), 5))

df_stacked_bar <- rbind(df_A, df_B, df_C,df_D)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Brand)) +
  geom_bar(position="fill", stat = "identity", color="black") +
  scale_y_continuous(labels=scales::percent_format()) +
  ylab("Market Share") +
  ggtitle("Market Share of Perfume Brands in City Z") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Perfume Brands", values=c("#f768a1", "#ae017e", "#fbb4b9", "#feebe2")) +
  annotate("label", x=2011, y = 0.15, label="D", fontface="bold") +
  annotate("label", x=2011, y = 0.45, label="C", fontface="bold") +
  annotate("label", x=2011, y = 0.75, label="B", fontface="bold") +
  annotate("label", x=2011, y = 0.95, label="A", fontface="bold")

stacked_bar_chart