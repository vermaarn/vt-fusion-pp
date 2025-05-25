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
# ## Area Chart
# Q: Approximately, what is brand C's total sales as a proportion of brand B's total sales from Jan 01 to Mar 15? \
# A. 20% \
# B. 50% \
# C. 60% * \
# D. 90%
#
#

set.seed(1234)
dates <- seq(as.Date("2022-01-01"), as.Date("2022-03-15"), by="days")
df_A <- data.frame(x=dates, y=sample(seq(from=9000, to=10000, by=100), size=74, replace=TRUE), Brand=rep(c("A"), 74))
df_B <- data.frame(x=dates, y=sample(seq(from=24000, to=25000, by=100), size=74, replace=TRUE), Brand=rep(c("B"), 74))
df_C <- data.frame(x=dates, y=sample(seq(from=14000, to=15000, by=100), size=74, replace=TRUE), Brand=rep(c("C"), 74))

df_area <- rbind(df_A, df_B, df_C)
df_area_total <- df_area %>%
  group_by(x) %>%
  mutate(total = sum(y))
area_chart <- ggplot(df_area, aes(x=x, y=y, fill=Brand, alpha = 0.5)) +
  geom_area() +
  ylab("Sales ($)") +
  ggtitle("Sales for Cereal Brands A, B, C") +
  coord_cartesian(ylim=c(10000,50000), expand=FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        panel.grid.major = element_line(color="gray80"),
        legend.position = "none") +
  scale_fill_manual(name="Cereal Brands", values=c("#5e3c99", "#fdb863", "#e66101")) +
  annotate("label", x=as.Date("2022-02-08"), y = 12500, label="C", fontface="bold") +
  annotate("label", x=as.Date("2022-02-08"), y = 25000, label="B", fontface="bold") +
  annotate("label", x=as.Date("2022-02-08"), y = 45000, label="A", fontface="bold")
area_chart