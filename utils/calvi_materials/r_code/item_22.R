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
# ## Line chart (sort points)
# Q: True or False: The number of visitors at airport X is decreasing from 2000 to 2005. \
# A. True \
# B. False * \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_years = seq(from=2000, to=2005)
x_labels<-sample(seq(from=2000, to=2005))

df_sort_line <- data.frame(x=x_years, y=sort(sample(seq(from=5000, to=50000, by=5000), size=6, replace=FALSE), decreasing=TRUE))

sort_line_chart <- ggplot(data=df_sort_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    ylim(0, 50000) +
    scale_x_continuous(labels = x_labels) +
    ylab("Number of Visitors") +
    ggtitle("Number of Visitors at Airport X") +
    coord_cartesian(expand = FALSE) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

sort_line_chart