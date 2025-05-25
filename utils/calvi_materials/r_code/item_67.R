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
# ## Problem 2
# Q: Which of the following is true about Restaurant R? \
# A. It is more popular in region B than in C. \
# B. It is more popular in region E than in D. \
# C. It is less popular in region A than in C. * \
# D. It is less popular in region C than in D.
#

set.seed(3)
df_map <- map_data("world")
high <- rep(c("Very Low"), 36000)
intermediate <- rep(c("Intermediate"), 11338)
low <- rep(c("Low"), 30000)
very_high <- rep(c("High"), 22000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = labels)
df_map$Distribution[df_map$region == "Antarctica"] <- "Very Low"

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.05, color="black") +
  ggtitle("Popularity of Global Chain Restaurant R") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-50, y=-10, label="C", size=3, fontface="bold") +
  annotate("label", x=-108, y=58, label="D", size=3, fontface="bold") +
  annotate("label", x=-40, y=75, label="E", size=3, fontface="bold")
map <- map + scale_fill_manual(name="Popularity", breaks=c("High", "Intermediate", "Low", "Very Low"), values=c("#2c7fb8", "#41b6c4", "#a1dab4", "#ffffcc"))
map