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
# ## Choropleth map (inverted color scale)
# Q: True or False: WY has a higher risk of bacteria Z infection than ND. \
# A. True * \
# B. False \
# C. Cannot be inferred / Inadequate Information
#

set.seed(1234)
df_map <- us_map(regions = "states")
high <- rep(c("High"), 7126)
intermediate <- rep(c("Intermediate"), 1537)
low <- rep(c("Low"), 2000)
very_high <- rep(c("Very High"), 3000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = sort(labels))

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  ggtitle("Risk of Bacteria Z Infection") +
  theme_void() +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="North Dakota"]))-50000, y=mean(unlist(df_map$y[df_map$full=="North Dakota"])), label=state.abb[grep("North Dakota", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Texas"])), y=mean(unlist(df_map$y[df_map$full=="Texas"])), label=state.abb[grep("Texas", state.name)], color="black", size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Wyoming"])), y=mean(unlist(df_map$y[df_map$full=="Wyoming"])), label=state.abb[grep("Wyoming", state.name)], color="black", size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Nevada"])), y=mean(unlist(df_map$y[df_map$full=="Nevada"]))+100000, label=state.abb[grep("Nevada", state.name)], size=2, fontface="bold")

map <- map + scale_fill_manual(name="Risk Level", breaks=c("Very High", "High", "Intermediate", "Low"), values=c("#fef0d9", "#fdcc8a", "#fc8d59", "#d7301f"))
map