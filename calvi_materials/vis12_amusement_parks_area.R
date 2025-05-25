library(tidyverse)
library(ggplot2)
library(ggh4x)

# Parameters
line_asp_ratio <- 10/16
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

# Data
set.seed(1234)
dates <- seq(1, 8)
df_A <- data.frame(x=dates, y=c(5000, 5000, 5000, 5000, 5000, 5000, 5000, 5000), Brand=rep(c("A"), 8))
df_B <- data.frame(x=dates, y=c(10000, 10000, 10000, 10000, 10000, 10000, 10000, 10000), Brand=rep(c("B"), 8))
df_C <- data.frame(x=dates, y=c(29000, 29000, 29000, 29000, 29000, 29000, 29000, 29000), Brand=rep(c("C"), 8))

df_area <- rbind(df_A, df_B, df_C)

# Visualization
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