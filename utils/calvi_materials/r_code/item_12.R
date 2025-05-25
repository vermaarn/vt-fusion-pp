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
# ## Bar chart (left arrow)
# Q: True or False: The annual number of trees planted in town Z has been increasing from 1960 to 1980. \
# A. True \
# B. False * \
# C. Cannot be inferred / Inadequate Information
#

set.seed(12)
df_rand<-data.frame(x=seq(from=1960, to=1980), y=sort(sample(seq(from=500, to=2000, by=5), size=21, replace=FALSE), decreasing=TRUE))
bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="olivedrab", color="black") +
  scale_x_reverse()+
  ylab("Number of Trees Planted") +
  xlab("") +
  ggtitle("Number of Trees Planted Annually in Town Z") +
  theme_classic() +
  theme(
        axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("segment", x=1961, xend=1979, y=-200, yend=-200, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(ylim=c(0, 2000), expand = FALSE, clip="off")

bar_plot