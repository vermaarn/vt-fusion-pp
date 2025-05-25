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
# ## Bar chart
# Q: The residents of town Y are voting on a favorite hiking trail, and half of the votes have been counted. The poll closes on Sep 01, 2022. Which of the following is true? \
# A. Hiking trail A will be voted as the favorite trail. \
# B. Hiking trail B will be voted as the favorite trail. \
# C. Hiking trail C will be voted as the favorite trail. \
# D. Too early to say. *
#

set.seed(3)
x_values <- c("Trail A", "Trail B", "Trail C")
df_bar_highlight <- data.frame(x=x_values, y=sample(seq(from=1000, to=3000, by=5), size=3,replace=TRUE))

bar_trails <- ggplot(data=df_bar_highlight, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="palegreen4", color="black") +
  coord_cartesian(expand=FALSE) +
  ylab("Number of Votes") +
  ggtitle("Results on Aug 01, 2022 for Three Hiking Trails in Town Y") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )
bar_trails