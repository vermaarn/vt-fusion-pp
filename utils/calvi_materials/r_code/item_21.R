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
# ## Bar Chart (sort bars)
# Q: Assuming today is May 10 and given the chart below, which statement about rainfall (mm) is true for the past 14 days? \
# A: The amount of rainfall peaked at the beginning of the past 14 days. \
# B: There was more rainfall at the beginning than at the end of the past 14 days. * \
# C: None of the days had lower than 40mm of rainfall. \
# D: The amount of rainfall peaked at the end of the past 14 days.
#

set.seed(12)
x = as.character(seq(as.Date("2022-04-27"), as.Date("2022-05-10"), by="days"))
x_labels<-sample(seq(as.Date("2022-04-27"), as.Date("2022-05-10"), by="days"))

x_date_labels <- format(x_labels, format="%b %d")


df_bar<-data.frame(x=x, y=sort(sample(seq(from=20, to=100, by=1), size=14, replace=FALSE)))

bar_plot <- ggplot(data=df_bar, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="steelblue",
    color="black"
    ) +
  ylab("Rainfall (mm)") +
  ggtitle("Rainfall per Day") +
  scale_x_discrete(labels = x_date_labels) +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot