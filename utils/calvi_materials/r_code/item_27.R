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
# ## Line Chart
# Q: True or False: GDP per capita for country Z grew faster from 2000 to 2003 than from 2005 to 2008. \
# A. True * \
# B. False \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_labels <- seq(from=2000, to=2009)
y_values <- c(0, 3000, 6000, 9000, 12000, 15000, 22000, 29000, 36000, 40000)
y_labels <- c("10K", "", "20K", "", "30K", "", "31K", "", "32K", "", "33K", "", "35K", "", "37K", "", "40K")
df_rand<-data.frame(x=seq(from=2000, to=2009), y=y_values)

line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  geom_point(size=2)+
  geom_hline(yintercept = seq(0,40000,2500), alpha = 0.25)+
  ylim(0, 40000)+
  scale_y_continuous(labels = y_labels, breaks = seq(0,40000,2500)) +
  scale_x_continuous(labels = x_labels, breaks = x_labels) +
  ylab("GDP per Capita ($)") +
  ggtitle("Annual GDP per Capita for Country Z") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        text = element_text(size = 14))

line_plot