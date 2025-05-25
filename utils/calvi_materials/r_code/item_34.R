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
# ## Line Chart
# Q: Company A sells a board game. Assuming today is Jun 01, 2022, which of the following statements is true? \
# A: Copies sold per year fell sharply in 2022. \
# B: 2004 has more copies sold than 2003. \
# C: Copies sold per year has been strictly increasing since 2003. \
# D: None of the above *
#

set.seed(123)
x <- seq(from=2003, to=2022)
y <- sample(seq(from=1500, to=1700, by=5), size=20, replace=FALSE)
y[length(y)] <- 1000

df_line <- data.frame(x=x,y=y)

line_plot <- ggplot(data=df_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    geom_point(size=2) +
    ylim(0,2000)+
    ylab("Copies Sold") +
    scale_x_continuous(labels=x, breaks=x)+
    ggtitle("Copies of Board Game Sold per Year") +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          axis.text.x = element_text(angle=45, vjust=0.5),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot