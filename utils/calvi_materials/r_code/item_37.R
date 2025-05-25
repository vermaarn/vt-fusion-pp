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
# ## Area chart
# Q: Assuming today is May 01, 2022, which of the following statements is true? \
# A: The number of new employees per year fell sharply in 2022. \
# B: Company Z had more new employees in 2018 than in 2020. \
# C: The total number of employees in company Z decreased in 2022. \
# D: None of the above *
#
#

set.seed(123)
x_dates <- seq(from=2015, to=2022)
y_sales <- sort(sample(seq(from=500, to=2000, by=2), size=8, replace=TRUE))
y_sales[length(y_sales)] <- 400
df_aggregation_area <- data.frame(x=x_dates, y=y_sales)

aggregation_area_chart <- ggplot(data=df_aggregation_area, aes(x=x, y=y)) +
  geom_area(stat = "identity", fill="tan2") +
  geom_line() +
  geom_point(fill="tan2", color = 'black', shape = 21, size = 2, stroke=1) +
  coord_cartesian(expand = FALSE, clip="off") +
  ylim(0, 1800) +
  ylab("Number of New Employees") +
  ggtitle("Number of New Employees per Year in Company Z") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = line_asp_ratio)

aggregation_area_chart