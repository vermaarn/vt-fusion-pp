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
# # Missing Normalization
# ## Choropleth map
# Q: Which region had the highest number of confirmed cases per 1,000 people? \
# A. A \
# B. B \
# C. C \
# D. Cannot be inferred / Inadequate Information *
#

set.seed(21)
df_map <- map_data("world")
data_1 <- sample(seq(7000, 10000, 500), size=10000, replace=TRUE)
data_2 <- sample(seq(2000, 6000, 500), size=12000, replace=TRUE)
data_3 <- sample(seq(100, 1000, 500), size=66000, replace=TRUE)
data_4 <- sample(seq(4000, 8000, 500), size=11338, replace=TRUE)
labels <- sample(c(data_1, data_2, data_3, data_4))
df_map <- df_map %>%
  mutate(Cases = labels)

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Cases), size=0.05, color="black") +
  ggtitle("Confirmed Cases for an Unknown Infection") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
    legend.spacing.y = unit(0.5, 'cm')
  ) +
  scale_fill_gradient(name="Confirmed Cases", low="#fdcc8a", high="#d7301f")+
  annotate("label", x=135, y=-25, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-40, y=75, label="C", size=3, fontface="bold")

map