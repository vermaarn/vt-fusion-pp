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
# ## Problem 2
# Q: Which of the following is true about the education level of residents in city Z? \
# A. There are fewer residents whose education level is Associate degree than those with a High School degree. \
# B. The majority of residents have a graduate degree. \
# C. More than 60% of residents have a Bachelor's degree or above. * \
# D. None of the above.
#

data_pie <- data.frame(
  group=c("Graduate degree", "Bachelor's degree", "Associate degree", "High school degree", "Below high school"),
  value=c(25,41,12,5,17)
)

pie_chart_5 <- ggplot(data_pie, aes(x="", y=value, fill=group)) +
  geom_bar(stat="identity", width=1, color="white") +
  ggtitle("Education Level (Highest Degree Earned) of Residents in City Z") +
  coord_polar("y", start=0) +
  scale_fill_discrete(labels=c('Graduate degree', "Bachelor's degree", 'Associate degree', "High school degree","Below high school")) +
  geom_text(aes(label = paste0(value, "%")), position = position_stack(vjust=0.5)) +
  labs(x =NULL, y = NULL, fill = NULL) +
  guides(fill = guide_legend(title = "Highest Degree Earned")) +
  scale_fill_manual(breaks=c("Graduate degree", "Bachelor's degree", "Associate degree", "High school degree", "Below high school"), values=c("#44AA99", "#88CCEE", "#F7EAAB", "#CC6677", "#AA4499")) +
  theme_void()

pie_chart_5