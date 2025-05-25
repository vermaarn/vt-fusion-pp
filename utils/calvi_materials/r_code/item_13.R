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
# ## Bar Chart (inverted x-axis)
# Q: What is the trend of the number of bookstores in city Z from 2000 to 2020? \
# A: Increasing * \
# B: Deceasing \
# C: Constant
#

set.seed(12)
df_rand<-data.frame(x=seq(from=2000, to=2020), y=sort(sample(seq(from=30, to=85, by=1), size=21, replace=FALSE)))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="steelblue",
    color="black"
    ) +
  scale_x_reverse()+
  ylab("Number of Bookstores") +
  ggtitle("Number of Bookstores in City Z") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot