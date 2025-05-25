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
# # Pie Chart
# ## Problem 1
# Q: Which of the following is true about the market share of grocery stores in town Z? \
# A. Store C has a higher market share than store B. \
# B. Store B has the second highest market share. * \
# C. Store A has less than half of the total market share. \
# D. None of the above.
#

data_pie <- data.frame(
  group=LETTERS[1:3],
  value=c(55,25,20)
)

pie_labels <- paste0(data_pie$group, "\n", data_pie$value, "%")
pie_chart <- ggplot(data_pie, aes(x="", y=value, fill=group)) +
  geom_bar(stat="identity", width=1, color="white") +
  ggtitle("Market Share of Grocery Stores in Town Z") +
  coord_polar("y", start=0) +
  geom_text(aes(label = pie_labels), position = position_stack(vjust=0.5)) +
  labs(x =NULL, y = NULL, fill = NULL) +
  scale_fill_manual(values=c("#43a2ca", "#7bccc4", "#bae4bc")) +
  theme_void() + # remove background, grid, numeric labels
  theme(legend.position = "none")

pie_chart