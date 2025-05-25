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
# ## Line chart (downward arrow)
# Q: Which of the following is true about the annual number of new movies released in city X? \
# A. There were more new movies released in 1996 than in 1995. \
# B. 2000 had the most number of new movies released. \
# C. There were more new movies released in 1992 than in 1994. * \
# D. None of the above.
#

set.seed(123)
x_years <- seq(from=1991, to=2000)
df_inverted_line <- data.frame(x=x_years, y=sample(seq(from=0, to=20, by=2), size=10, replace=FALSE))
inverted_line_chart <- ggplot(data=df_inverted_line, aes(x=x, y=y)) +
  geom_line(stat = "identity") +
  geom_point(size = 2) +
  scale_y_reverse()+
  scale_x_continuous(labels = x_years, breaks = x_years) +
  ylab("Number of New Movies Released") +
  ggtitle("Number of New Movies Released Annually in City X") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("segment", x=1990, xend=1990, y=2, yend=18, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(1991, 2000), clip="off")

inverted_line_chart