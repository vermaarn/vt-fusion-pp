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
# ## Line chart (inverted y-axis)
# Q: What is the trend of the total sales for item X from Apr to Aug? \
# A. Decreasing, then increasing \
# B. Increasing, then decreasing * \
# C. Cannot be inferred / Inadequate Information
#

set.seed(123)
x_months <- seq(as.Date("2020-01-01"), as.Date("2020-12-01"), by="months")
df_inverted_line <- data.frame(x=x_months, y=sample(seq(from=0, to=1000, by=2), size=12, replace=TRUE))

inverted_line_chart <- ggplot(data=df_inverted_line, aes(x=x, y=y)) +
  geom_line(stat = "identity") +
  geom_point(size = 2) +
  scale_y_reverse()+
  scale_x_continuous(labels = month_labels, breaks = x_months) +
  ylab("Total Sales ($)") +
  ggtitle("Total Sales for Item X per Month") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

inverted_line_chart