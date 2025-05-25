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
# ## Pie chart
# Q: True or False: More than half of the people in county Z prefer reading at night. \
# A. True \
# B. False * \
# C. Cannot be inferred / Inadequate Information
#

data_pie <- data.frame(
  group=c("Morning", "Night"),
  value=c(55, 45)
)

pie_labels <- paste0(data_pie$value, "%")
pie_labels[2] <- ""
pie_highlight <- ggplot(data_pie, aes(x="", y=value, fill=group)) +
  geom_bar(stat="identity", width=1, color="white") +
  ggtitle("Preferred Time for Reading for People in County Z") +
  coord_polar("y", start=0) +
  geom_text(aes(label = pie_labels, fontface="bold"), position = position_stack(vjust=0.5)) +
  labs(x =NULL, y = NULL, fill = NULL) +
  guides(fill = guide_legend(title = "Time of day")) +
  theme_void() +
  annotate("text", x=1, y=25, size=4, label="45%", color="gray60")

pie_highlight <- pie_highlight + scale_fill_manual(breaks=c("Morning" , "Night"), values=c("#d95f0e", "gray90"))
pie_highlight