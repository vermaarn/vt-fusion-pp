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
# # Line Chart
# ## Problem 1
# Q: Which of the following about the monthly number of new clients is true? \
# A: It increased from Sep to Dec for company B. * \
# B: It decreased from Mar to Jun for company A. \
# C: It is higher in Feb for company B than company A. \
# D: None of the above.
#

set.seed(123)
x_values = seq(from=1,to=12,by=1)
y_c1 = c(55,51,74,71,73,74,50,52,49,53,60,75)
y_c2 = c(51,55,53,72,77,56,60,59,61,62,55,52)
df_A <- data.frame(x=x_values, y=y_c1, Company=rep(c("B"), 12))
df_B <- data.frame(x=x_values, y=y_c2, Company=rep(c("A"), 12))

df_lines <- rbind(df_A, df_B)

lines_chart <- ggplot(df_lines, aes(x=x, y=y, color=Company)) +
  geom_line(position = "identity") +
  geom_point(aes(shape=Company), size=2) +
  ylab("Number of New Clients") +
  ggtitle("Monthly Number of New Clients in 2021") +
  scale_x_continuous(labels = month_labels, breaks = x_values) +
  coord_cartesian(ylim=c(0,100), expand=TRUE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
    ) +
  scale_color_manual(name="Company", values=c("#810f7c", "#8c96c6"))
lines_chart