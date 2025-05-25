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
# ## Pie Chart (wrong sizes of the pie slices)
# Q: Are there more households with exactly 1 car than households with exactly 2 cars? \
# A. Yes \
# B. No \
# C. Cannot be inferred / Inadequate Information *
#

data_pie <- data.frame(
  group=c("0","1","2","3+"),
  value=c(30,25,35,10)
)

wrong_value = c(15,55,20,10)
pie_labels <- paste0("  ", data_pie$group, " Cars \n", wrong_value, "%")
pie_labels[2] <- sub("Cars", "Car", pie_labels[2])

invalid_pie <- ggplot(data_pie, aes(x="", y=value, fill=group)) +
  geom_bar(stat="identity", width=1, color="white") +
  ggtitle("Household Car Ownership in City Z") +
  coord_polar("y", start=0) +
  geom_text(aes(label = pie_labels), position = position_stack(vjust=0.5)) +
  labs(x =NULL, y = NULL, fill = NULL) +
  guides(fill = guide_legend(title = "Number of Cars Owned")) +
  scale_fill_manual(values=c("#ae017e", "#f768a1", "#fbb4b9", "#feebe2")) +
  theme_void() +
  theme(legend.position = "none")

invalid_pie