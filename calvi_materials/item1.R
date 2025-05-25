library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)

# Parameters
map_asp_ratio <- 11/16

# Generate map data
set.seed(123)
df_map <- us_map(regions = "states")
df_map <- df_map %>%
  mutate(Distribution = sample(c("High (10+)"), size=13663, replace=TRUE))

df_map$Distribution[1500] <- "Intermediate (5 - 9)"
df_map$Distribution[1501] <- "Low (0 - 4)"

# Create visualization
map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Sunny Days in the Summer") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))) 

map <- map + scale_fill_manual(name="Sunny Days", values=c("#de2d26", "#fc9272", "#fee0d2")) 