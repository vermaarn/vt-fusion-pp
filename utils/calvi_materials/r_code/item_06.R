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
# ## Line chart (y axis 0 - 100)
# Q: What is the trend for the percentage of bacteria Z from 1970 to 2020? \
# A. Generally increasing * \
# B. Generally decreasing \
# C. Generally constant \
# D. Cannot be inferred / Inadequate Information *
#

set.seed(123)
df_rand <- data.frame(x = 1970:2020, y= rnorm(51,0:51/25+2, 0.2))
line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  ylim(0, 100)+
  ylab("% of bacteria Z detected") +
  ggtitle("Percentage of Bacteria Z Detected in Population") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot