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
# ## Stacked bar chart
# Q: Assuming today is Apr 10, 2022, did the total number of cars parked in the three parking lots fall sharply in 2022? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#
#

set.seed(123)
x_years <- seq(from=2018, to=2022)
df_A <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=5, replace=TRUE), Lot=rep(c("A"), 5))
df_B <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=5, replace=TRUE), Lot=rep(c("B"), 5))
df_C <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=5, replace=TRUE), Lot=rep(c("C"), 5))

df_A$y[length(df_A$y)] <- 500
df_B$y[length(df_B$y)] <- 400
df_C$y[length(df_C$y)] <- 600

df_aggregation_stacked_bar <- rbind(df_A, df_B, df_C)

aggregation_stacked_bar_chart <- ggplot(df_aggregation_stacked_bar, aes(x=x, y=y, fill=Lot)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylab("Number of Cars") +
  ggtitle("Number of Cars in Parking Lots A, B, C") +
  coord_cartesian(ylim=c(0, 15000), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio,
        legend.position = "none") +
  scale_fill_manual(name="Parking Lots", values=c("#d95f0e", "#fec44f", "#fff7bc")) +
  annotate("label", x=2018, y = 2500, label="C", fontface="bold") +
  annotate("label", x=2018, y = 7500, label="B", fontface="bold") +
  annotate("label", x=2018, y = 11500, label="A", fontface="bold")

aggregation_stacked_bar_chart