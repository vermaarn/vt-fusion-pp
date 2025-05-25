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
# # Misleading Annotations
# ## Bar chart
# Q: In town X, what is the approximate average number of customers at mall A from Jan to Mar? \
# A. 200 \
# B. 300 \
# C. 400 * \
# D. 500
#

set.seed(3)
x_months <- seq(as.Date("2000-01-01"), as.Date("2000-03-01"), by="months")
df_bar_highlight <- data.frame(x=x_months, y=c(300, 500, 400))

bar_highlight <- ggplot(data=df_bar_highlight, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="slategrey", color="black") +
  geom_hline(yintercept = c(300), linetype="dashed", size=1) +
  coord_cartesian(expand=FALSE, clip="off") +
  ylab("Number of Customers") +
  ggtitle("Number of Customers at Mall A in Town X") +
  scale_x_continuous(labels=month_labels[1:3], breaks = x_months) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("text", x= as.Date("2000-04-01"), y=280, label="Average")
bar_highlight