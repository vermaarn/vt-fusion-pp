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


# ## Problem 2
# Q: Which of the following is true about the advertising expense breakdown of company Z in countries A, B, and C? \
# A: Company Z had the highest total advertising expense in country B. \
# B: Advertising expense for TV & radio was higher than that from social media in country A. \
# C: In country C, company Z had less advertising expense for direct mail than the other two methods. * \
# D: None of the above.
#

set.seed(123)
dates <- c("Country A", "Country B", "Country C")
df_A <- data.frame(x=dates, y=sample(seq(from=10, to=15, by=1), size=3, replace=TRUE), Advertisement=rep(c("Direct Mail"), 3))
df_B <- data.frame(x=dates, y=sample(seq(from=20, to=25, by=1), size=3, replace=TRUE), Advertisement=rep(c("TV & Radio"), 3))
df_C <- data.frame(x=dates, y=sample(seq(from=30, to=50, by=1), size=3, replace=TRUE), Advertisement=rep(c("Social Media"), 3))

df_A$y[2] <- 10
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Advertisement)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylab("Advertising Expense (million $)") +
  ggtitle("Advertising Expense Breakdown of Company Z") +
  coord_cartesian(ylim=c(0,100), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Advertisement Methods", values=c("#238443", "#78c679", "#c2e699")) +
  annotate("label", x="Country A", y = 10, label="TV & Radio", fontface="bold") +
  annotate("label", x="Country A", y = 40, label="Social Media", fontface="bold") +
  annotate("label", x="Country A", y = 67, label="Direct Mail", fontface="bold")
stacked_bar_chart