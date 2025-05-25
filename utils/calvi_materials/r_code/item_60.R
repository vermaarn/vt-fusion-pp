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
# # Area Chart
# ## Problem 1
# Q: Is the total number of beers consumed by person Z in the first half of 2005 higher than that in the second half? \
# A. Yes * \
# B. No \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_years = seq(from=1, to=12)

df_sort_area <- data.frame(x=x_years, y=sort(sample(seq(from=10, to=30, by=2), size=12, replace=TRUE), decreasing=TRUE))
df_sort_area$y[8] <- 22
df_sort_area$y[10] <- 20

sort_area_chart <- ggplot(data=df_sort_area, aes(x=x, y=y)) +
    geom_area(stat = "identity", fill="tomato2") +
    geom_line()+
    ylim(0, 40) +
    scale_x_continuous(labels = month_labels, breaks = x_years) +
    ylab("Number of Beers") +
    ggtitle("Number of Beers Consumed per Month by Person Z in 2005") +
    coord_cartesian(expand = FALSE) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
          aspect.ratio = line_asp_ratio)

sort_area_chart