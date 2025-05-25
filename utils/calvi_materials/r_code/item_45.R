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
# # Concealed Uncertainty
# ## Choropleth map
# Q: Assuming today is May 01, and half of the votes from each state for a favorite ice cream brand have been counted. The color of each state corresponds to the brand that has received the most votes in that state so far. The brand with the most number of colored states will be the most popular brand, and the results will be finalized on May 15. Which of the following is true? \
# A. A will be the most popular brand of ice cream. \
# B. B will be the least popular brand of ice cream. \
# C. C will be the most popular brand of ice cream. \
# D. Too early to say. *
#

set.seed(123)
df_map <- us_map(regions = "states")
data_A <- rep(c("A"), 10000)
data_B <- rep(c("B"), 1663)
data_C <- rep(c("C"), 2000)
labels <- sample(c(data_A, data_B, data_C))
df_map <- df_map %>%
  mutate(distribution = sort(labels))

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=distribution), size=0.08, color="black") +
  ggtitle("Popularity of Three Ice Cream Brands") +
  theme_void() +
  theme(axis.title.x=element_blank(),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = map_asp_ratio)

map <- map + scale_fill_manual(name="Ice Cream Brands", values=c("#8856a7", "#9ebcda", "#e0ecf4"))
map