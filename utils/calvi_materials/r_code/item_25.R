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
# ## 100% Stacked bar chart (sort by last segment)
# Q: Which of the following is true about the three brands of shampoo in city Y from 2001 to 2005? \
# A. The market share of brand C is on an increasing trend from 2001 to 2005. \
# B. Brand B had the largest market share in 2001 compared to its market share in the other years. \
# C. The market share of brand C is higher in 2001 than in 2002. * \
# D. None of the above
#

set.seed(123)
x_years <- seq(from=2001, to=2005)
x_year_labels <- sample(seq(from=2001, to=2005))

df_A <- data.frame(x=x_years, y=sample(seq(from=500, to=1000, by=1), size=5, replace=TRUE), Brand=rep(c("A"), 5))
df_B <- data.frame(x=x_years, y=sample(seq(from=500, to=2000, by=1), size=5, replace=TRUE), Brand=rep(c("B"), 5))
df_C <- data.frame(x=x_years, y=sort(sample(seq(from=500, to=3000, by=1), size=5, replace=TRUE)), Brand=rep(c("C"), 5))
df_C$y[4] <- 1800
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Brand)) +
  geom_bar(position="fill", stat = "identity", color="black") +
  scale_y_continuous(labels=scales::percent_format()) +
  scale_x_continuous(labels=x_year_labels, breaks = x_years) +
  ylab("Market Share") +
  ggtitle("Market Share of Shampoo Brands in City Y") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Shampoo Brands", values=c("#1c9099", "#a6bddb", "#ece2f0")) +
  annotate("label", x=2001, y = 0.125, label="C", fontface="bold") +
  annotate("label", x=2001, y = 0.55, label="B", fontface="bold") +
  annotate("label", x=2001, y = 0.90, label="A", fontface="bold")

stacked_bar_chart