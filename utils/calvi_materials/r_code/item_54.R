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


# ## Problem 2
# Q: Which statement about the daily number of traffic accidents from Jan 01 to Jan 15 in state Z is true? \
# A: It was higher on Jan 08 than Jan 07. \
# B: All of the days had more than 25 accidents. \
# C: It increased from Jan 11 to Jan 15. * \
# D: It decreased from Jan 03 to Jan 07.
#

set.seed(123)
df_rand <- data.frame(x=seq(as.Date("2001-01-01"), as.Date("2001-01-15"), by="days"), y=c(20,23,25,22,23,26,30,28,33,34,33,35,40,42,45))

x_labels <- format(df_rand$x, format="%b %d")
bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="coral3",
    color="black"
    ) +
  coord_cartesian(ylim=c(0,50), expand=FALSE) +
  scale_x_continuous(labels=x_labels, breaks=df_rand$x) +
  ylab("Number of Traffic Accidents") +
  ggtitle("Daily Number of Traffic Accidents in State Z") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.text.x = element_text(angle=45, vjust=0.5),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot