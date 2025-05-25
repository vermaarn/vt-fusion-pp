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
# ## Area chart (inverted y-axis; area above)
# Q: What is the trend of the total number of apples harvested in farm X from Jan 11 to Jan 14? \
# A. Decreasing, then increasing * \
# B. Increasing, then decreasing  \
# C. Cannot be inferred / Inadequate Information
#
#

set.seed(123)
x_dates <- seq(as.Date("2022-01-10"), as.Date("2022-01-14"), by="days")
df_inverted_area <- data.frame(x=x_dates, y=sample(seq(from=50, to=1000, by=2), size=5, replace=TRUE))

inverted_area_chart <- ggplot(data=df_inverted_area, aes(x=x, y=y)) +
  geom_area(stat = "identity", fill="aquamarine4") +
  geom_line() +
  scale_y_reverse() +
  coord_cartesian(ylim=c(1100, 0), expand = FALSE) +
  ylab("Total Number of Apples") +
  ggtitle("Total Number of Apples Harvested per Day in Farm X") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = line_asp_ratio)

inverted_area_chart