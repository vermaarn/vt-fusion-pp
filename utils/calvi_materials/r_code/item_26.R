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
#
#
#
#
# # Manipulation of Scales - Inappropriate Use of Scale Function
# ## Bar Chart
# Q: Approximately, what is the number of votes for candidate A as a proportion of those for candidate B? \
# A. 50% \
# B. 60% \
# C. 70% \
# D. 80% *
#
#

set.seed(12)
x_dates <- c("A", "B", "C")
y_labels <- c(0, 250, 800, 900, 1000)

df_scale_bar <- data.frame(x=x_dates, y=c(500, 1000, 400))

scale_bar_chart <- ggplot(df_scale_bar, aes(x=x, y=y)) +
  geom_bar(stat = "identity", fill="darkkhaki", color="black") +
  scale_y_continuous(labels=y_labels) +
  ylab("Number of Votes") +
  ggtitle("Votes for Three Candidates in an Election in Town Z") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
      aspect.ratio = bar_asp_ratio,
      axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
      plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))
scale_bar_chart