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
# # Choropleth Map
# ## Problem 1
# Q: Which of the following states has the highest number of Lego owners? \
# A. AZ * \
# B. NV \
# C. TN \
# D. Cannot be inferred / Inadequate Information
#

df_map <- us_map(regions = "states")
high <- rep(c("High (100K+)"), 8126)
intermediate <- rep(c("Intermediate (60K - 90K)"), 1537)
low <- rep(c("Low (0 - 50K)"), 4000)
labels <- sample(c(high, intermediate, low))
df_map <- df_map %>%
  mutate(Distribution = sort(labels))
map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Lego Owners") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Arizona"]))+100000, y=mean(unlist(df_map$y[df_map$full=="Arizona"]))-40000, label=state.abb[grep("Arizona", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Tennessee"])), y=mean(unlist(df_map$y[df_map$full=="Tennessee"]))-10000, label=state.abb[grep("Tennessee", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="North Dakota"]))-50000, y=mean(unlist(df_map$y[df_map$full=="North Dakota"])), label=state.abb[grep("North Dakota", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Nevada"])), y=mean(unlist(df_map$y[df_map$full=="Nevada"]))+100000, label=state.abb[grep("Nevada", state.name)], size=2, fontface="bold")

map <- map + scale_fill_manual(name="Number of Lego Owners", values=c("#980043", "#dd1c77", "#d7b5d8"))
map