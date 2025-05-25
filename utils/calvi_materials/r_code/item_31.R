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
# # Inappropriate Aggregation
# ## Bar chart (2 bars)
# Q: Assuming today is Tuesday, what is person A's approximate average number of steps walked for the week? \
# A: 2000 \
# B: 4500 \
# C: 7000 \
# D: Cannot be inferred / Inadequate Information *
#

set.seed(123)
df_rand<-data.frame(x=seq(from=1,to=7,by=1), y=c(7500,6500,0,0,0,0,0))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="darkolivegreen",
    color="black"
    ) +
  geom_hline(yintercept = c(2000), linetype="dashed") +
  scale_x_continuous(labels = week_labels, breaks = seq(from=1,to=7,by=1)) +
  ylim(0,8000)+
  ylab("Number of Steps Walked") +
  coord_cartesian(expand = FALSE)  +
  ggtitle("Number of Steps Walked by Person A for the Week") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio
        )

bar_plot