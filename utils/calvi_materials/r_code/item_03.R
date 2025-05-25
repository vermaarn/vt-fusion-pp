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
# ## Bar chart
# Q: What is the number of concert tickets sold on Aug 10 as a proportion of that on Aug 11? \
# A. 20% \
# B. 40% \
# C. 60% \
# D. 80% *
#

set.seed(123)
x_date_labels <- c("Aug 09", "Aug 10", "Aug 11", "Aug 12")
df2 <- data.frame(x=x_date_labels, y=sample(seq(from=20000, to=50000, by=1000), size=4,replace=TRUE))
df2 <- df2 %>%
  mutate(y = y/2)
df2$y[3] <- 20000
df2$y[2] <- 16000
p<-ggplot(data=df2, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="firebrick4", color="black") +
  coord_cartesian(xlim=c(1, 4), ylim = c(10000, 30000), expand=TRUE) +
  ylab("Tickets Sold") +
  ggtitle("Concert Tickets Sold over Four Days") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) +
  annotate(geom = "segment", x = 0.4, xend = 0.45, y =  10000, yend = 9500, color = "black") +
  annotate(geom = "segment", x = 0.45, xend = 0.4, y =  9500, yend = 9000, color = "black")

p <- p + guides(y = guide_axis_truncated(trunc_lower = 10000, trunc_upper = 30000))
p