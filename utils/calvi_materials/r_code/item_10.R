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
# # Manipulation of Scales - Unconventional Scale Directions
# ## Choropleth map (arrow on legend)
# Q: True or False: Predatory species Z is more prevalent in NC than in AZ. \
# A. True \
# B. False * \
# C. Cannot be inferred / Inadequate Information
#

set.seed(8)
df_map <- us_map(regions = "states")
high <- rep(c("  "), 7126)
intermediate <- rep(c(" "), 1537)
low <- rep(c("    Low"), 2000)
very_high <- rep(c("    Very High"), 3000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = labels)
map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  ggtitle("Prevalence of Predatory Species Z in Each State") +
  theme_void() +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Washington"]))+60000, y=mean(unlist(df_map$y[df_map$full=="Washington"])), label=state.abb[grep("Washington", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Arizona"]))+100000, y=mean(unlist(df_map$y[df_map$full=="Arizona"]))-40000, label=state.abb[grep("Arizona", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="South Dakota"]))-80000, y=mean(unlist(df_map$y[df_map$full=="South Dakota"]))+30000, label=state.abb[grep("South Dakota", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="North Carolina"]))+140000, y=mean(unlist(df_map$y[df_map$full=="North Carolina"]))+20000, label=state.abb[grep("North Carolina", state.name)], size=2, fontface="bold") +
  annotate("segment", x=3320000, xend=3320000, y=-1400000, yend=-600000, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(-2100000, 2616293), clip="off")

map <- map + scale_fill_manual(name="Prevalence of Predatory Species Z", breaks=c("    Very High", "  ", " ", "    Low"), values=c("#fef0d9", "#fdcc8a", "#fc8d59", "#d7301f"))
map