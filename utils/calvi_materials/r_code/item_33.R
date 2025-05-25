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
#
#
#
# ## Line chart
# Q: Assuming today is May 15, 2022, is the number of tourists on island Z increasing from 2015 to 2022? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#

set.seed(123)
x <- seq(from=2015, to=2022)
y <- sort(sample(seq(from=1000, to=5000, by=10), size=8, replace=FALSE))
y[length(y)] <- 2000

df_line <- data.frame(x=x,y=y)

line_plot <- ggplot(data=df_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    geom_point(size=2) +
    ylim(0,5000)+
    ylab("Number of Tourists") +
    scale_x_continuous(labels=x, breaks=x)+
    ggtitle("Number of Tourists on Island Z per Year") +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) +
    annotate("segment", x=2021, xend=2022, y=3980, yend=2000, size=0.5, color="white", linetype="dashed")

line_plot