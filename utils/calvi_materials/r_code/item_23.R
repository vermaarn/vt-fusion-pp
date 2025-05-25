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
# ## Area chart (sort points)
# Q: Is the total number of shirts sold by company Z in the first half of 2021 higher than that in the second half? \
# A. Yes \
# B. No * \
# C. Cannot be inferred / Inadequate Information
#
#

set.seed(123)
x_years = seq(from=1, to=12)
x_labels_1_6 <- sample(month_labels[1:6])
x_labels_7_12 <- sample(month_labels[7:12])
x_labels <- c(x_labels_7_12, x_labels_1_6)

df_sort_area <- data.frame(x=x_years, y=sort(sample(seq(from=2000, to=5000, by=200), size=12, replace=TRUE), decreasing=TRUE))

sort_area_chart <- ggplot(data=df_sort_area, aes(x=x, y=y)) +
    geom_area(stat = "identity", fill="mediumpurple") +
    geom_line() +
    ylim(0, 6000) +
    scale_x_continuous(labels = x_labels, breaks = x_years) +
    ylab("Shirts Sold") +
    ggtitle("Shirts Sold per Month by Company Z in 2021") +
    coord_cartesian(expand = FALSE) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
          aspect.ratio = line_asp_ratio)

sort_area_chart