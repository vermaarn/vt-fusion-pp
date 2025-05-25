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
# ## Pie Chart (< 100%)
# Q: Does cell phone brand A have more than half of the total market share? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#

data_pie <- data.frame(
  group=LETTERS[1:3],
  value=c(60,30,20)
)

wrong_value = c(40, 30, 20)

pie_labels <- paste0(data_pie$group, "\n", wrong_value, "%")

more_pie <- ggplot(data_pie, aes(x="", y=value, fill=group)) +
  geom_bar(stat="identity", width=1, color="white") +
  ggtitle("Market Share of Cell Phone Brands in City Z") +
  coord_polar("y", start=0) +
  geom_text(aes(label = pie_labels), position = position_stack(vjust=0.5)) +
  labs(x =NULL, y = NULL, fill = NULL) +
  scale_fill_manual(values=c("#8856a7", "#9ebcda", "#e0ecf4"))  +
  theme_void() +
  theme(legend.position = "none")

more_pie