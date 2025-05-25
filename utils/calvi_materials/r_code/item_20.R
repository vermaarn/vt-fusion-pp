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
# # Manipulation of Scales - Inappropriate Order
# ## Choropleth map
# Q: Which of the following is true about the prevalence of the plant species Y? \
# A. It is more prevalent in region C than in A. \
# B. It is more prevalent in region D than in E. \
# C. It is less prevalent in region B than in C. \
# D. It is less prevalent in region C than in D. *
#

set.seed(321)
df_map <- map_data("world") #99338
high <- rep(c("Very Low"), 66000)
intermediate <- rep(c("Intermediate"), 11338)
low <- rep(c("Low"), 10000)
very_high <- rep(c("High"), 12000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = labels)

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.05, color="black") +
  ggtitle("Geographic Distribution of Plant Species Y") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-50, y=-10, label="C", size=3, fontface="bold") +
  annotate("label", x=135, y=-25, label="D", size=3, fontface="bold") +
  annotate("label", x=90, y=-77, label="E", size=3, fontface="bold", fill="white")

map <- map + scale_fill_manual(name="Prevalence of Y", breaks=c("High", "Intermediate", "Low", "Very Low"), values=c("#d7301f", "#fdcc8a", "#fef0d9", "#fc8d59"))
map