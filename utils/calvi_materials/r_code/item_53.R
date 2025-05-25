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
# # --- Normal non-trick Questions (15Qs) --- \
#
# # Bar Chart
# ## Problem 1
# Q: What is the number of visitors at theater A as a proportion of that at theater B in 2001? \
# A. 40% \
# B. 50% * \
# C. 60% \
# D. 70%
#

df2 <- data.frame(x=c('A', 'B'), y=c(5000, 10000))

p<-ggplot(data=df2, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="thistle4", color="black") +
  coord_cartesian(ylim=c(0,10000), expand=FALSE) +
  scale_x_discrete(labels = c("Theater A","Theater B")) +
  ylab("Number of Visitors") +
  ggtitle("Number of Visitors at Movie Theaters in 2001") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))
p