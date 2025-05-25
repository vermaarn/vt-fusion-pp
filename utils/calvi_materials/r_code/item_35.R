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


# ## Stacked bar chart (last bar dotted)
# Q: Assuming today is Feb 20, 2022, which of the following is true about the vegetables planted by the three farms? \
# A. All three farms planted fewer vegetables in 2022 than they did in the previous years. \
# B. All three farms planted more vegetables in 2022 than they did in the previous years. \
# C. All three farms planted about the same amount of vegetables in 2022 than they did in the previous years. \
# D. None of the above *
#

set.seed(123)
x_years <- seq(from=2019, to=2022)
df_A <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=4, replace=TRUE), Farm=rep(c("A"), 4))
df_B <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=4, replace=TRUE), Farm=rep(c("B"), 4))
df_C <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=4, replace=TRUE), Farm=rep(c("C"), 4))

df_A$y[length(df_A$y)] <- 900
df_A$y[1] <- 8000
df_A$y[length(df_A$y) - 1] <- 5000
df_B$y[length(df_B$y)] <- 300
df_B$y[length(df_B$y) - 2] <- 1000
df_C$y[length(df_C$y)] <- 1000
df_C$y[length(df_C$y) - 2] <- 6000

df_aggregation_stacked_bar <- rbind(df_A, df_B, df_C)
df_aggregation_stacked_bar <- df_aggregation_stacked_bar %>%
  mutate(alpha_val = ifelse(x==2022, "1", "1"))


aggregation_stacked_bar_chart <- ggplot(df_aggregation_stacked_bar, aes(x=x, y=y, fill=Farm, alpha=alpha_val)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylim(0, 15000) +
  ylab("Vegetables Planted") +
  ggtitle("Vegetables Planted Annually by Three Farms") +
  coord_cartesian( expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio,
        legend.position = "none") +
  scale_alpha_manual(values=c("0.5"=0.5, "1"=1), guide="none") +
  annotate("segment", x=2021.5, xend=2022.5, y=1000, yend=1000, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2021.5, xend=2022.5, y=1300, yend=1300, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2021.5, xend=2022.5, y=2200, yend=2200, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2021.55, xend=2021.55, y=0, yend=2200, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2022.45, xend=2022.45, y=0, yend=2200, size=0.5, color="white", linetype="dashed") +
  annotate("label", x=2019, y = 1000, label="C", fontface="bold") +
  annotate("label", x=2019, y = 3500, label="B", fontface="bold") +
  annotate("label", x=2019, y = 9000, label="A", fontface="bold")

aggregation_stacked_bar_chart <- aggregation_stacked_bar_chart + scale_fill_manual(name="Farms", values=c("#31a354", "#addd8e", "#f7fcb9"))
aggregation_stacked_bar_chart