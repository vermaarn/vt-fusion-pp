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


# ## Choropleth map (some variety)
# Q: Do U.S. states have a more similar number of windy days in the summer or in the winter? \
# A. Summer \
# B. Winter \
# C. Cannot be inferred / Inadequate Information *
#

set.seed(7)
df_map <- us_map(regions = "states")
high <- rep(c("High (16+)"), 11126)
intermediate <- rep(c("Intermediate (8 - 15)"), 2536)
low <- rep(c("Low (0 - 7)"), 1)
labels <- sample(c(high, intermediate, low))
df_map <- df_map %>%
  mutate(Distribution = labels)

df_map$Distribution[df_map$full == "Nebraska"] <- "High (16+)"
df_map$Distribution[df_map$full == "Oklahoma"] <- "High (16+)"
df_map$Distribution[df_map$full == "Alabama"] <- "Intermediate (8 - 15)"

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Windy Days in the Winter") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt")))

map <- map + scale_fill_manual(name="Windy Days", values=c("#31a354", "#a1d99b", "#e5f5e0"))

df_map_summer <- us_map(regions = "states")
high <- rep(c("High (16+)"), 2000)
intermediate <- rep(c("Intermediate (8 - 15)"), 3537)
low <- rep(c("Low (0 - 7)"), 8126)
labels <- sample(c(high, intermediate, low))
df_map_summer <- df_map_summer %>%
  mutate(Distribution = labels)

df_map_summer$Distribution[df_map_summer$full == "Alaska"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Wyoming"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Michigan"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Montana"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Nebraska"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "South Dakota"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Oklahoma"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Wisconsin"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Colorado"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Hawaii"] <- "High (16+)"

summer_map <- ggplot(df_map_summer, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Windy Days in the Summer") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))
  )

summer_map <- summer_map + scale_fill_manual(name="Windy Days", values=c("#31a354", "#a1d99b", "#e5f5e0"))

combined_windy <- plot_grid(summer_map, map, nrow=2)
combined_windy