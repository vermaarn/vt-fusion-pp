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
# ## Area Chart
# Q: Approximately, what is the total number of visitors at amusement park B as a proportion of that at amusement park C from May to December? \
# A. 33% * \
# B. 67% \
# C. 100% \
# D. 200%
#

set.seed(1234)
dates <- seq(1, 8)
df_A <- data.frame(x=dates, y=sample(seq(from=5000, to=7000, by=100), size=8, replace=TRUE), Brand=rep(c("A"), 8))
df_B <- data.frame(x=dates, y=sample(seq(from=10000, to=11000, by=10), size=8, replace=TRUE), Brand=rep(c("B"), 8))
df_C <- data.frame(x=dates, y=sample(seq(from=29000, to=30000, by=10), size=8, replace=TRUE), Brand=rep(c("C"), 8))

df_area <- rbind(df_A, df_B, df_C)
area_chart <- ggplot(df_area, aes(x=x, y=y, fill=Brand, alpha=0.5)) +
  geom_area() +
  ylab("Number of Visitors") +
  ggtitle("Number of Visitors at Three Amusement Parks in City Z") +
  coord_cartesian(xlim=c(1, 8), ylim=c(25000, 50000), expand=TRUE) +
  scale_x_continuous(labels=month_labels[5:12], breaks = dates) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        panel.grid.major = element_line(),
        legend.position = "none") +
  scale_fill_manual(name="Amusement Parks", values=c("#dd1c77", "#c994c7", "#e7e1ef")) +
  annotate(geom = "segment", x = 0.65, xend = 0.75, y =  25000, yend = 24350, color = "black") +
  annotate(geom = "segment", x = 0.75, xend = 0.65, y =  24350, yend = 23700, color = "black") +
  annotate("label", x=4.5, y = 26500, label="C", fontface="bold") +
  annotate("label", x=4.5, y = 34500, label="B", fontface="bold") +
  annotate("label", x=4.5, y = 43000, label="A", fontface="bold")


area_chart <- area_chart + guides(y = guide_axis_truncated(trunc_lower = 25000, trunc_upper = 50000))
area_chart