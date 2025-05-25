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
# ## Line chart
# Q: What is the trend of the average price of books from 1960 to 2020 in city Z? \
# A. Generally increasing \
# B. Generally decreasing \
# C. Generally constant \
# D. Cannot be inferred / Inadequate Information *
#
#

set.seed(123)
x_years <- seq(from=1997, to=2012)
df_selective_line <- data.frame(x=x_years, y=sample(seq(from=10, to=12, by=0.1), size=16, replace=FALSE))

cherry_picking_line_chart <- ggplot(data=df_selective_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    ylim(0, 25) +
    ylab("Price ($)") +
    scale_x_continuous(labels=x_years, breaks=x_years) +
    ggtitle("Average Price of Books over Time in City Z") +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
          )

cherry_picking_line_chart