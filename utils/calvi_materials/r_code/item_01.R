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


# 13 19 7 26 2 20 16 21 31 8 17 9 29 1 33 25 18 30 22 12 4 6 14 5 24 15 23 3 28 27 32 10 11 \
# t n t n t n n n a1 t n t n t a3 n n n n t t t t t n t n t n n a2 t t \
#
# # --- Trick Questions (52Qs) --- \
#
# # Manipulation of Scales - inappropriate scale range
# ## Choropleth map (all one color)
# Q: Do U.S. states have a more similar number of sunny days in the summer or in the winter? \
# A. Summer \
# B. Winter \
# C. Cannot be inferred / Inadequate Information *
#
#

set.seed(123)
df_map <- us_map(regions = "states")
df_map <- df_map %>%
  mutate(Distribution = sample(c("High (10+)"), size=13663, replace=TRUE))

df_map$Distribution[1500] <- "Intermediate (5 - 9)"
df_map$Distribution[1501] <- "Low (0 - 4)"

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Sunny Days in the Summer") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt")))

map <- map + scale_fill_manual(name="Sunny Days", values=c("#de2d26", "#fc9272", "#fee0d2"))
df_map_winter <- us_map(regions = "states")
high <- rep(c("High (10+)"), 2000)
intermediate <- rep(c("Intermediate (5 - 9)"), 3537)
low <- rep(c("Low (0 - 4)"), 8126)
labels <- sample(c(high, intermediate, low))
df_map_winter <- df_map_winter %>%
  mutate(Distribution = labels)

df_map_winter$Distribution[df_map_winter$full == "California"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Texas"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Florida"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Georgia"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Hawaii"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Arizona"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "South Carolina"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Nevada"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Michigan"] <- "High (10+)"

winter_map <- ggplot(df_map_winter, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Sunny Days in the Winter") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt")))

winter_map <- winter_map + scale_fill_manual(name="Sunny Days", values=c("#de2d26", "#fc9272", "#fee0d2"))

combined_sunny <- plot_grid(map, winter_map, nrow=2)
combined_sunny