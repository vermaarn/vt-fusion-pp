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
# # Cherry Picking/Selective Data
# ## Line chart
# Q: What is the trend of sales in gift shop A from Jan to Dec? \
# A. Generally increasing \
# B. Generally decreasing \
# C. Generally constant \
# D. Cannot be inferred / Inadequate Information *
#

set.seed(123)
x_dates <- seq(as.Date("2016-11-15"), as.Date("2016-12-20"), by="days")
df_selective_line <- data.frame(x=x_dates, y=sort(sample(seq(from=500, to=5000, by=2), size=36, replace=FALSE)))
x_labels <- seq(as.Date("2016-11-15"), as.Date("2016-12-20"), by="5 days")

x_date_labels <- format(x_labels, format="%b %d")
x_date_labels[1] <- ""
x_date_labels[length(x_date_labels)] <- ""

cherry_picking_line_chart <- ggplot(data=df_selective_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    ylab("Sales ($)") +
    ggtitle("Sales over Time in Gift Shop A") +
    scale_x_date(labels=x_date_labels, breaks=x_labels) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) +
    annotate("text", x=as.Date("2016-11-15"),  y=-492, size=3, label="Nov 15", fontface="bold") +
    annotate("text", x=as.Date("2016-12-20"),  y=-492, size=3, label="Dec 20", fontface="bold") +
    coord_cartesian(ylim=c(0, 6000), expand = TRUE, clip="off")

cherry_picking_line_chart