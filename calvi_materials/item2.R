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
df_map_winter <- us_map(regions = "states")
high <- rep(c("High (10+)"), 2000)
intermediate <- rep(c("Intermediate (5 - 9)"), 3537)
low <- rep(c("Low (0 - 4)"), 8126)
labels <- sample(c(high, intermediate, low))
df_map_winter <- df_map_winter %>%
  mutate(Distribution = labels)

# Set specific states
df_map_winter$Distribution[df_map_winter$full == "California"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Texas"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Florida"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Georgia"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Hawaii"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Arizona"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "South Carolina"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Nevada"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Michigan"] <- "High (10+)"

# Create visualization
winter_map <- ggplot(df_map_winter, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Sunny Days in the Winter") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))) 

winter_map <- winter_map + scale_fill_manual(name="Sunny Days", values=c("#de2d26", "#fc9272", "#fee0d2")) 