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
# ## Problem 2
# Q: Approximately, what is store C's total sales as a proportion of store B's total sales in 1995? \
# A. 40% \
# B. 60% \
# C. 80% \
# D. 100% *
#

set.seed(123)

x_values <- seq(from=1, to=12, by=1)

df_A <- data.frame(x=x_values, y=sample(seq(from=2000, to=3000, by=50), size=12, replace=TRUE), Store=rep(c("A"), 12))
df_B <- data.frame(x=x_values, y=sample(seq(from=5000, to=5500, by=50), size=12, replace=TRUE), Store=rep(c("B"), 12))
df_C <- data.frame(x=x_values, y=sample(seq(from=4800, to=5200, by=50), size=12, replace=TRUE), Store=rep(c("C"), 12))

df_area <- rbind(df_A, df_B, df_C)
area_chart <- ggplot(df_area, aes(x=x, y=y, fill=Store, alpha = 0.2)) +
  geom_area() +
  ylab("Sales ($)") +
  ggtitle("Monthly Sales in Sporting Goods Stores A, B, C in 1995") +
  scale_x_continuous(labels = month_labels, breaks = x_values) +
  coord_cartesian(ylim=c(0,15000), expand=FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        panel.grid.major = element_line(),
        legend.position = "none"
        ) +
  scale_fill_manual(name="Stores", values=c("#a1dab4", "#253494", "#2c7fb8")) +
  annotate("label", x=6.5, y = 12000, label="A", fontface="bold") +
  annotate("label", x=6.5, y = 7500, label="B", fontface="bold") +
  annotate("label", x=6.5, y = 2500, label="C", fontface="bold")

area_chart