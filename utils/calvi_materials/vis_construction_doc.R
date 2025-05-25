## -----------------------------------------------------------------------------------------------------------
library(tidyverse)
library(ggplot2)
library(usmap)
library(ggh4x)
library(cowplot)
library(colorspace)
library(colorblindr)
library(plotly)


## -----------------------------------------------------------------------------------------------------------
#Parameters of Visualizations
map_asp_ratio <- 11/16
bar_asp_ratio <- 16/16
line_asp_ratio <- 10/16
scatter_asp_ratio <- 9/16
x_label_size <- 12
y_label_size <- 12
month_labels <- c("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
week_labels <- c("Mon","Tue","Wed","Thu","Fri","Sat","Sun")


## -----------------------------------------------------------------------------------------------------------
set.seed(21901)
rand_seq <- sample(seq(from=1, to=33, by=1), size=33,replace=FALSE)
rand_seq
# 13 19  7 26  2 20 16 21 31  8 17  9 29  1 33 25 18 30 22 12  4  6 14  5 24 15 23  3 28 27 32 10 11
# t n t n t n n n a1 t n t n t a3 n n n n t t t t t n t n t n n a2 t t


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_map <- us_map(regions = "states")
df_map <- df_map %>%
  mutate(Distribution = sample(c("High (10+)"), size=13663, replace=TRUE))

df_map$Distribution[1500] <- "Intermediate (5 - 9)"
df_map$Distribution[1501] <- "Low (0 - 4)"

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Sunny Days in the Summer") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))) 
  
map <- map + scale_fill_manual(name="Sunny Days", values=c("#de2d26", "#fc9272", "#fee0d2"))
df_map_winter <- us_map(regions = "states")
high <- rep(c("High (10+)"), 2000)
intermediate <- rep(c("Intermediate (5 - 9)"), 3537)
low <- rep(c("Low (0 - 4)"), 8126)
labels <- sample(c(high, intermediate, low))
df_map_winter <- df_map_winter %>%
  mutate(Distribution = labels)

df_map_winter$Distribution[df_map_winter$full == "California"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Texas"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Florida"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Georgia"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Hawaii"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Arizona"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "South Carolina"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Nevada"] <- "High (10+)"
df_map_winter$Distribution[df_map_winter$full == "Michigan"] <- "High (10+)"

winter_map <- ggplot(df_map_winter, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Sunny Days in the Winter") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))) 
  
winter_map <- winter_map + scale_fill_manual(name="Sunny Days", values=c("#de2d26", "#fc9272", "#fee0d2"))

combined_sunny <- plot_grid(map, winter_map, nrow=2)
combined_sunny



## -----------------------------------------------------------------------------------------------------------
set.seed(7)
df_map <- us_map(regions = "states")
high <- rep(c("High (16+)"), 11126)
intermediate <- rep(c("Intermediate (8 - 15)"), 2536)
low <- rep(c("Low (0 - 7)"), 1)
labels <- sample(c(high, intermediate, low))
df_map <- df_map %>%
  mutate(Distribution = labels)

df_map$Distribution[df_map$full == "Nebraska"] <- "High (16+)"
df_map$Distribution[df_map$full == "Oklahoma"] <- "High (16+)"
df_map$Distribution[df_map$full == "Alabama"] <- "Intermediate (8 - 15)"

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Windy Days in the Winter") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))) 

map <- map + scale_fill_manual(name="Windy Days", values=c("#31a354", "#a1d99b", "#e5f5e0"))

df_map_summer <- us_map(regions = "states")
high <- rep(c("High (16+)"), 2000)
intermediate <- rep(c("Intermediate (8 - 15)"), 3537)
low <- rep(c("Low (0 - 7)"), 8126)
labels <- sample(c(high, intermediate, low))
df_map_summer <- df_map_summer %>%
  mutate(Distribution = labels)

df_map_summer$Distribution[df_map_summer$full == "Alaska"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Wyoming"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Michigan"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Montana"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Nebraska"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "South Dakota"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Oklahoma"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Wisconsin"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Colorado"] <- "High (16+)"
df_map_summer$Distribution[df_map_summer$full == "Hawaii"] <- "High (16+)"

summer_map <- ggplot(df_map_summer, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Windy Days in the Summer") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=10, r=0, b=20, l=0, unit="pt"))
  ) 

summer_map <- summer_map + scale_fill_manual(name="Windy Days", values=c("#31a354", "#a1d99b", "#e5f5e0"))

combined_windy <- plot_grid(summer_map, map, nrow=2)
combined_windy



## -----------------------------------------------------------------------------------------------------------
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


## -----------------------------------------------------------------------------------------------------------
df2 <- data.frame(x=c('Store A', 'Store B'), y=c(35, 40))
p<-ggplot(data=df2, aes(x=x, y=y)) +
  geom_bar(stat="identity", 
           fill="steelblue",
           color="black") + 
  coord_cartesian(ylim=c(34,40), expand=FALSE) + 
  ylab("Price ($)") +
  ggtitle("Water Bottle Price from Stores A and B") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

p



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
dates <- seq(as.Date("2022-05-06"), as.Date("2022-05-09"), by="days")
df_A <- data.frame(x=dates, y=sample(seq(from=500, to=1000, by=1), size=4, replace=TRUE), Station=rep(c("A"), 4))
df_B <- data.frame(x=dates, y=sample(seq(from=500, to=2000, by=1), size=4, replace=TRUE), Station=rep(c("B"), 4))
df_C <- data.frame(x=dates, y=sample(seq(from=500, to=3000, by=1), size=4, replace=TRUE), Station=rep(c("C"), 4))

df_A$y[2] <- 700
df_B$y[1] <- 500
df_C$y[1] <- 1500
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Station)) +
  geom_bar(position="stack", stat = "identity", color = "black") +
  ylab("Number of Visitors") +
  ggtitle("Visitors at Three Train Stations in Four Days in City Z") +
  coord_cartesian(ylim=c(1000,4000), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Train Stations", values=c("#2c7fb8", "#7fcdbb", "#edf8b1")) +
  annotate("label", x=as.Date("2022-05-06"), y = 2500, label="A", fontface="bold") +
  annotate("label", x=as.Date("2022-05-06"), y = 1750, label="B", fontface="bold") +
  annotate("label", x=as.Date("2022-05-06"), y = 1250, label="C", fontface="bold")
stacked_bar_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_rand <- data.frame(x = 1970:2020, y= rnorm(51,0:51/25+2, 0.2))
line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  ylim(0, 100)+
  ylab("% of bacteria Z detected") + 
  ggtitle("Percentage of Bacteria Z Detected in Population") + 
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_rand<-data.frame(x=seq(from=1970, to=2020), y=sort(sample(seq(from=0, to=1, by=0.01), size=51, replace=FALSE)))
line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  ylim(0, 1000)+
  ylab("% of billionaires in country Z") + 
  ggtitle("Percentage of Billionaires in Country Z") + 
  theme_classic() +
  theme(axis.title.x=element_blank(), 
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot


## -----------------------------------------------------------------------------------------------------------
set.seed(1234)
dates <- seq(1, 8)
df_A <- data.frame(x=dates, y=sample(seq(from=5000, to=7000, by=100), size=8, replace=TRUE), Brand=rep(c("A"), 8))
df_B <- data.frame(x=dates, y=sample(seq(from=10000, to=11000, by=10), size=8, replace=TRUE), Brand=rep(c("B"), 8))
df_C <- data.frame(x=dates, y=sample(seq(from=29000, to=30000, by=10), size=8, replace=TRUE), Brand=rep(c("C"), 8))

df_area <- rbind(df_A, df_B, df_C)
area_chart <- ggplot(df_area, aes(x=x, y=y, fill=Brand, alpha=0.5)) +
  geom_area() +
  ylab("Number of Visitors") + 
  ggtitle("Number of Visitors at Three Amusement Parks in City Z") +
  coord_cartesian(xlim=c(1, 8), ylim=c(25000, 50000), expand=TRUE) +
  scale_x_continuous(labels=month_labels[5:12], breaks = dates) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        panel.grid.major = element_line(),
        legend.position = "none") +
  scale_fill_manual(name="Amusement Parks", values=c("#dd1c77", "#c994c7", "#e7e1ef")) +
  annotate(geom = "segment", x = 0.65, xend = 0.75, y =  25000, yend = 24350, color = "black") +
  annotate(geom = "segment", x = 0.75, xend = 0.65, y =  24350, yend = 23700, color = "black") +
  annotate("label", x=4.5, y = 26500, label="C", fontface="bold") +
  annotate("label", x=4.5, y = 34500, label="B", fontface="bold") +
  annotate("label", x=4.5, y = 43000, label="A", fontface="bold")


area_chart <- area_chart + guides(y = guide_axis_truncated(trunc_lower = 25000, trunc_upper = 50000))
area_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(1234)
dates <- seq(as.Date("2022-01-01"), as.Date("2022-03-15"), by="days")
df_A <- data.frame(x=dates, y=sample(seq(from=9000, to=10000, by=100), size=74, replace=TRUE), Brand=rep(c("A"), 74))
df_B <- data.frame(x=dates, y=sample(seq(from=24000, to=25000, by=100), size=74, replace=TRUE), Brand=rep(c("B"), 74))
df_C <- data.frame(x=dates, y=sample(seq(from=14000, to=15000, by=100), size=74, replace=TRUE), Brand=rep(c("C"), 74))

df_area <- rbind(df_A, df_B, df_C)
df_area_total <- df_area %>% 
  group_by(x) %>% 
  mutate(total = sum(y))
area_chart <- ggplot(df_area, aes(x=x, y=y, fill=Brand, alpha = 0.5)) +
  geom_area() +
  ylab("Sales ($)") + 
  ggtitle("Sales for Cereal Brands A, B, C") +
  coord_cartesian(ylim=c(10000,50000), expand=FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        panel.grid.major = element_line(color="gray80"),
        legend.position = "none") +
  scale_fill_manual(name="Cereal Brands", values=c("#5e3c99", "#fdb863", "#e66101")) +
  annotate("label", x=as.Date("2022-02-08"), y = 12500, label="C", fontface="bold") +
  annotate("label", x=as.Date("2022-02-08"), y = 25000, label="B", fontface="bold") +
  annotate("label", x=as.Date("2022-02-08"), y = 45000, label="A", fontface="bold")
area_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(8)
df_map <- us_map(regions = "states")
high <- rep(c("  "), 7126)
intermediate <- rep(c(" "), 1537)
low <- rep(c("    Low"), 2000)
very_high <- rep(c("    Very High"), 3000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = labels)
map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  ggtitle("Prevalence of Predatory Species Z in Each State") +
  theme_void() +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Washington"]))+60000, y=mean(unlist(df_map$y[df_map$full=="Washington"])), label=state.abb[grep("Washington", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Arizona"]))+100000, y=mean(unlist(df_map$y[df_map$full=="Arizona"]))-40000, label=state.abb[grep("Arizona", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="South Dakota"]))-80000, y=mean(unlist(df_map$y[df_map$full=="South Dakota"]))+30000, label=state.abb[grep("South Dakota", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="North Carolina"]))+140000, y=mean(unlist(df_map$y[df_map$full=="North Carolina"]))+20000, label=state.abb[grep("North Carolina", state.name)], size=2, fontface="bold") +
  annotate("segment", x=3320000, xend=3320000, y=-1400000, yend=-600000, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(-2100000, 2616293), clip="off")

map <- map + scale_fill_manual(name="Prevalence of Predatory Species Z", breaks=c("    Very High", "  ", " ", "    Low"), values=c("#fef0d9", "#fdcc8a", "#fc8d59", "#d7301f"))
map



## -----------------------------------------------------------------------------------------------------------
set.seed(1234)
df_map <- us_map(regions = "states")
high <- rep(c("High"), 7126)
intermediate <- rep(c("Intermediate"), 1537)
low <- rep(c("Low"), 2000)
very_high <- rep(c("Very High"), 3000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = sort(labels))

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  ggtitle("Risk of Bacteria Z Infection") +
  theme_void() +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="North Dakota"]))-50000, y=mean(unlist(df_map$y[df_map$full=="North Dakota"])), label=state.abb[grep("North Dakota", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Texas"])), y=mean(unlist(df_map$y[df_map$full=="Texas"])), label=state.abb[grep("Texas", state.name)], color="black", size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Wyoming"])), y=mean(unlist(df_map$y[df_map$full=="Wyoming"])), label=state.abb[grep("Wyoming", state.name)], color="black", size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Nevada"])), y=mean(unlist(df_map$y[df_map$full=="Nevada"]))+100000, label=state.abb[grep("Nevada", state.name)], size=2, fontface="bold")

map <- map + scale_fill_manual(name="Risk Level", breaks=c("Very High", "High", "Intermediate", "Low"), values=c("#fef0d9", "#fdcc8a", "#fc8d59", "#d7301f"))
map


## -----------------------------------------------------------------------------------------------------------
set.seed(12)
df_rand<-data.frame(x=seq(from=1960, to=1980), y=sort(sample(seq(from=500, to=2000, by=5), size=21, replace=FALSE), decreasing=TRUE))
bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="olivedrab", color="black") +
  scale_x_reverse()+
  ylab("Number of Trees Planted") + 
  xlab("") +
  ggtitle("Number of Trees Planted Annually in Town Z") + 
  theme_classic() +
  theme(
        axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("segment", x=1961, xend=1979, y=-200, yend=-200, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(ylim=c(0, 2000), expand = FALSE, clip="off")

bar_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(12)
df_rand<-data.frame(x=seq(from=2000, to=2020), y=sort(sample(seq(from=30, to=85, by=1), size=21, replace=FALSE)))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="steelblue",
    color="black"
    ) +
  scale_x_reverse()+
  ylab("Number of Bookstores") + 
  ggtitle("Number of Bookstores in City Z") + 
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=1991, to=2000)
df_inverted_line <- data.frame(x=x_years, y=sample(seq(from=0, to=20, by=2), size=10, replace=FALSE))
inverted_line_chart <- ggplot(data=df_inverted_line, aes(x=x, y=y)) +
  geom_line(stat = "identity") +
  geom_point(size = 2) +
  scale_y_reverse()+
  scale_x_continuous(labels = x_years, breaks = x_years) +
  ylab("Number of New Movies Released") +
  ggtitle("Number of New Movies Released Annually in City X") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("segment", x=1990, xend=1990, y=2, yend=18, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(1991, 2000), clip="off")

inverted_line_chart



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- as.double(seq(from=20, to=1000))
transform <- function (x) {
  return (1000000-(x*x))
}
y_values <- unlist(lapply(x_values, transform))
y_values <- y_values + rnorm(981, mean = 50, sd=110000)
df_scatter <- data.frame(x=x_values, y=y_values)
df_scatter <- df_scatter %>%
  filter(y >= 2) %>%
  mutate(y = y / 1000) %>%
  mutate(x = x * 0.35)
scatter_plot <- ggplot(df_scatter, aes(x=x, y=y)) +
  geom_point() +
  ylim(0, 1500) +
  scale_y_reverse() +
  theme_classic() + 
  xlab("Sunlight Exposure (hours)") +
  ylab("Growth (mm)") +
  ggtitle("Hours of Sunlight per Month vs. Growth for Plant Species P") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  annotate("segment", x=-50, xend=-50, y=100, yend=1280, size=0.5, arrow=arrow(length = unit(3, "mm"))) +
  coord_cartesian(xlim=c(0, 350), clip="off")

scatter_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- as.double(seq(from=1, to=12, by=2))
transform <- function (x) {
  if (x < 2) {
    return (runif(1, min = 50, max = 500)) 
  } else if (x < 4) {
    return (runif(1, min = 65, max = 700)) 
  } else if (x < 6) {
    return (runif(1, min = 90, max = 1000)) 
  } else if (x < 8) {
    return (runif(1, min = 150, max = 1500)) 
  } else if (x < 10) {
    return (runif(1, min = 200, max = 1800)) 
  }
  return (runif(1, min = 300, max = 2000)) 
}
y_values <- unlist(lapply(x_values, transform))

df_bubble_scatter <- data.frame(x=x_values, y=y_values, Employees=sample(seq(from=500, to=5000, by=500), size=6, replace=TRUE))
df_bubble_scatter <- df_bubble_scatter %>%
  mutate(y = y/200)

bubble_scatter_plot <- ggplot(df_bubble_scatter, aes(x=x, y=y, size=Employees)) +
  geom_point(color="firebrick") +
  scale_size(range = c(15, 5), name = "Number of Employees") +
  theme_classic() +
  ylim(0, 10) +
  xlim(0, 12) +
  xlab("Number of Vacation Days per Year") +
  ylab("Employee Satisfaction Rating") +
  ggtitle("Annual Number of Vacation Days vs. Employee Satisfaction Rating in Company Z") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  annotate("text", x=7.6, y=5.9, label="B", fontface="bold") +
  annotate("text", x=9.6, y=7.9, label="C", fontface="bold") +
  annotate("text", x=1.9, y=0.4, label="A", fontface="bold") +
  annotate("text", x=11.5, y=1.6, label="D", fontface="bold")

bubble_scatter_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- as.double(seq(from=20, to=500))
transform <- function (x) {
  return (x*x / 5000 - 30)
}
y_values <- unlist(lapply(x_values, transform))

y_values <- y_values + rnorm(481, mean = 50, sd=5)

df_scatter <- data.frame(x=x_values, y=y_values)

scatter_plot <- ggplot(df_scatter, aes(x=x, y=y)) +
  geom_point() +
  scale_y_reverse() +
  theme_classic() + 
  xlab("Weight (lbs)") +
  ylab("Survival Rate (%)") +
  ggtitle("Weight vs. Survival Rate for Species Z") +
  theme (axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio)

scatter_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(321)
df_map <- map_data("world") #99338
high <- rep(c("Very Low"), 66000)
intermediate <- rep(c("Intermediate"), 11338)
low <- rep(c("Low"), 10000)
very_high <- rep(c("High"), 12000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = labels)

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.05, color="black") +
  ggtitle("Geographic Distribution of Plant Species Y") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-50, y=-10, label="C", size=3, fontface="bold") +
  annotate("label", x=135, y=-25, label="D", size=3, fontface="bold") +
  annotate("label", x=90, y=-77, label="E", size=3, fontface="bold", fill="white")

map <- map + scale_fill_manual(name="Prevalence of Y", breaks=c("High", "Intermediate", "Low", "Very Low"), values=c("#d7301f", "#fdcc8a", "#fef0d9", "#fc8d59"))
map



## -----------------------------------------------------------------------------------------------------------
set.seed(12)
x = as.character(seq(as.Date("2022-04-27"), as.Date("2022-05-10"), by="days")) 
x_labels<-sample(seq(as.Date("2022-04-27"), as.Date("2022-05-10"), by="days"))

x_date_labels <- format(x_labels, format="%b %d")


df_bar<-data.frame(x=x, y=sort(sample(seq(from=20, to=100, by=1), size=14, replace=FALSE)))

bar_plot <- ggplot(data=df_bar, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="steelblue",
    color="black"
    ) +
  ylab("Rainfall (mm)") +
  ggtitle("Rainfall per Day") +
  scale_x_discrete(labels = x_date_labels) +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years = seq(from=2000, to=2005)
x_labels<-sample(seq(from=2000, to=2005))

df_sort_line <- data.frame(x=x_years, y=sort(sample(seq(from=5000, to=50000, by=5000), size=6, replace=FALSE), decreasing=TRUE))

sort_line_chart <- ggplot(data=df_sort_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    ylim(0, 50000) +
    scale_x_continuous(labels = x_labels) +
    ylab("Number of Visitors") +
    ggtitle("Number of Visitors at Airport X") +
    coord_cartesian(expand = FALSE) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

sort_line_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years = seq(from=1, to=12)
x_labels_1_6 <- sample(month_labels[1:6])
x_labels_7_12 <- sample(month_labels[7:12])
x_labels <- c(x_labels_7_12, x_labels_1_6)

df_sort_area <- data.frame(x=x_years, y=sort(sample(seq(from=2000, to=5000, by=200), size=12, replace=TRUE), decreasing=TRUE))

sort_area_chart <- ggplot(data=df_sort_area, aes(x=x, y=y)) +
    geom_area(stat = "identity", fill="mediumpurple") +
    geom_line() +
    ylim(0, 6000) +
    scale_x_continuous(labels = x_labels, breaks = x_years) +
    ylab("Shirts Sold") +
    ggtitle("Shirts Sold per Month by Company Z in 2021") +
    coord_cartesian(expand = FALSE) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
          aspect.ratio = line_asp_ratio)

sort_area_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values_A <- as.double(seq(from=10, to=20, by=2))
x_values_B <- as.double(seq(from=15, to=30, by=2))
x_values_C <- as.double(seq(from=25, to=60, by=2))
x_values_D <- as.double(seq(from=45, to=90, by=2))
transform_A <- function (x) {
    return (runif(1, min = 1, max = 500)) 
}
transform_B <- function (x) {
  if (x < 20) {
    return (runif(1, min = 1, max = 550)) 
  } 
  return (runif(1, min = 50, max = 650)) 

}
transform_C <- function (x) {
  if (x < 30) {
    return (runif(1, min = 50, max = 550)) 
  } else if (x < 40) {
    return (runif(1, min = 65, max = 600)) 
  }
  return (runif(1, min = 90, max = 650)) 
}
transform_D <- function (x) {
  if (x < 40) {
    return (runif(1, min = 50, max = 200)) 
  } else if (x < 50) {
    return (runif(1, min = 180, max = 300)) 
  } else if (x < 60) {
    return (runif(1, min = 280, max = 500)) 
  }
  return (runif(1, min = 200, max = 1000)) 
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_C <- unlist(lapply(x_values_C, transform_C))
y_values_D <- unlist(lapply(x_values_D, transform_D))

df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, group=rep(c("Somewhat Active"), 6))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, group=rep(c("Active"), 8))
df_scatter_C <- data.frame(x=x_values_C, y=y_values_C, group=rep(c("Highly Active"), 18))
df_scatter_D <- data.frame(x=x_values_D, y=y_values_D, group=rep(c("Not Active"), 23))
df_scatter_C$x[df_scatter_C$y <= 102][1] <- 26

df_scatter_random <- rbind(df_scatter_A, df_scatter_B, df_scatter_C, df_scatter_D)
df_scatter_random <- df_scatter_random %>%
  mutate(y = y/100) %>%
  mutate(x = x*0.2)
scatter_random_plot <- ggplot(df_scatter_random, aes(x=x, y=y, color=group)) +
  geom_point(size=2) +
  theme_classic() +
  xlab("Average Hours of Sleep per Day") +
  ylab("Stress Level Score") +
  ggtitle("Sleep Hours vs. Stress Level for People with Different Activeness Levels") +
  scale_color_manual(name='Activeness', breaks = c("Active", "Highly Active", "Not Active", "Somewhat Active"), values = c("Somewhat Active"="#253494", "Active"="#2c7fb8", "Not Active"="#41b6c4", "Highly Active"="#a1dab4")) +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio,
        panel.grid.major = element_line(color="gray80"))


scatter_random_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=2001, to=2005)
x_year_labels <- sample(seq(from=2001, to=2005))

df_A <- data.frame(x=x_years, y=sample(seq(from=500, to=1000, by=1), size=5, replace=TRUE), Brand=rep(c("A"), 5))
df_B <- data.frame(x=x_years, y=sample(seq(from=500, to=2000, by=1), size=5, replace=TRUE), Brand=rep(c("B"), 5))
df_C <- data.frame(x=x_years, y=sort(sample(seq(from=500, to=3000, by=1), size=5, replace=TRUE)), Brand=rep(c("C"), 5))
df_C$y[4] <- 1800
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Brand)) +
  geom_bar(position="fill", stat = "identity", color="black") +
  scale_y_continuous(labels=scales::percent_format()) +
  scale_x_continuous(labels=x_year_labels, breaks = x_years) +
  ylab("Market Share") +
  ggtitle("Market Share of Shampoo Brands in City Y") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Shampoo Brands", values=c("#1c9099", "#a6bddb", "#ece2f0")) +
  annotate("label", x=2001, y = 0.125, label="C", fontface="bold") +
  annotate("label", x=2001, y = 0.55, label="B", fontface="bold") +
  annotate("label", x=2001, y = 0.90, label="A", fontface="bold")
  
stacked_bar_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(12)
x_dates <- c("A", "B", "C")
y_labels <- c(0, 250, 800, 900, 1000)

df_scale_bar <- data.frame(x=x_dates, y=c(500, 1000, 400))

scale_bar_chart <- ggplot(df_scale_bar, aes(x=x, y=y)) +
  geom_bar(stat = "identity", fill="darkkhaki", color="black") +
  scale_y_continuous(labels=y_labels) +
  ylab("Number of Votes") +
  ggtitle("Votes for Three Candidates in an Election in Town Z") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
      aspect.ratio = bar_asp_ratio,
      axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
      plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))
scale_bar_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_labels <- seq(from=2000, to=2009)
y_values <- c(0, 3000, 6000, 9000, 12000, 15000, 22000, 29000, 36000, 40000)
y_labels <- c("10K", "", "20K", "", "30K", "", "31K", "", "32K", "", "33K", "", "35K", "", "37K", "", "40K")
df_rand<-data.frame(x=seq(from=2000, to=2009), y=y_values)

line_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_line(stat="identity") +
  geom_point(size=2)+
  geom_hline(yintercept = seq(0,40000,2500), alpha = 0.25)+
  ylim(0, 40000)+
  scale_y_continuous(labels = y_labels, breaks = seq(0,40000,2500)) + 
  scale_x_continuous(labels = x_labels, breaks = x_labels) +
  ylab("GDP per Capita ($)") + 
  ggtitle("Annual GDP per Capita for Country Z") + 
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        text = element_text(size = 14))

line_plot



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
set.seed(12)
df_map <- map_data("world") #99338
high <- rep(c("5001 - 10000"), 7000)
intermediate <- rep(c("1 - 5000"), 10000)
low <- rep(c("0"), 2338)
very_high <- rep(c("10000+"), 80000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Amount = labels)

df_map$Amount[df_map$region == "Argentina"] <- "1 - 5000"
df_map$Amount[df_map$region == "Colombia"] <- "10000+"
df_map$Amount[df_map$region == "Cameroon"] <- "10000+"
df_map$Amount[df_map$region == "Brazil"] <- "0"

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Amount), size=0.05, color="white") +
  ggtitle("Average Amount of Precipitation over 15 Years") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=100, y=60, label="B", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=-50, y=-12, label="C", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=135, y=-25, label="D", size=2, fontface="bold", label.padding=unit(0.1, "lines")) +
  annotate("label", x=90, y=-77, label="E", size=2, fontface="bold", label.padding=unit(0.1, "lines"))

map <- map + scale_fill_manual(name="Average Amount of Precipitation (mm)", breaks=c("10000+", "5001 - 10000", "1 - 5000", "0"), values=c("#253494", "#2c7fb8", "#41b6c4", "gray"))
map



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_rand<-data.frame(x=seq(from=1,to=7,by=1), y=c(7500,6500,0,0,0,0,0))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="darkolivegreen",
    color="black"
    ) +
  geom_hline(yintercept = c(2000), linetype="dashed") +
  scale_x_continuous(labels = week_labels, breaks = seq(from=1,to=7,by=1)) +
  ylim(0,8000)+
  ylab("Number of Steps Walked") + 
  coord_cartesian(expand = FALSE)  +
  ggtitle("Number of Steps Walked by Person A for the Week") + 
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio
        )

bar_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_rand<-data.frame(x=seq(from=1,to=7,by=1), y=c(33,39,33,35,0,0,0))

bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="steelblue",
    color="black"
    ) +
  geom_hline(yintercept = c(20), linetype="dashed") +
  scale_x_continuous(labels = week_labels, breaks = seq(from=1,to=7,by=1)) +
  ylab("Energy Usage (kWh)") + 
  ylim(0, 40) +
  coord_cartesian(expand = FALSE)  +
  ggtitle("Energy Usage for the Week") + 
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio
        )

bar_plot


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x <- seq(from=2015, to=2022)
y <- sort(sample(seq(from=1000, to=5000, by=10), size=8, replace=FALSE))
y[length(y)] <- 2000

df_line <- data.frame(x=x,y=y)

line_plot <- ggplot(data=df_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    geom_point(size=2) +
    ylim(0,5000)+
    ylab("Number of Tourists") + 
    scale_x_continuous(labels=x, breaks=x)+
    ggtitle("Number of Tourists on Island Z per Year") + 
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) +
    annotate("segment", x=2021, xend=2022, y=3980, yend=2000, size=0.5, color="white", linetype="dashed")

line_plot


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x <- seq(from=2003, to=2022)
y <- sample(seq(from=1500, to=1700, by=5), size=20, replace=FALSE)
y[length(y)] <- 1000

df_line <- data.frame(x=x,y=y)

line_plot <- ggplot(data=df_line, aes(x=x, y=y)) +
    geom_line(stat="identity") +
    geom_point(size=2) +
    ylim(0,2000)+
    ylab("Copies Sold") + 
    scale_x_continuous(labels=x, breaks=x)+
    ggtitle("Copies of Board Game Sold per Year") + 
    theme_classic() +
    theme(axis.title.x=element_blank(),
          axis.text.x = element_text(angle=45, vjust=0.5),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=2019, to=2022)
df_A <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=4, replace=TRUE), Farm=rep(c("A"), 4))
df_B <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=4, replace=TRUE), Farm=rep(c("B"), 4))
df_C <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=4, replace=TRUE), Farm=rep(c("C"), 4))

df_A$y[length(df_A$y)] <- 900
df_A$y[1] <- 8000
df_A$y[length(df_A$y) - 1] <- 5000
df_B$y[length(df_B$y)] <- 300
df_B$y[length(df_B$y) - 2] <- 1000
df_C$y[length(df_C$y)] <- 1000
df_C$y[length(df_C$y) - 2] <- 6000

df_aggregation_stacked_bar <- rbind(df_A, df_B, df_C)
df_aggregation_stacked_bar <- df_aggregation_stacked_bar %>%
  mutate(alpha_val = ifelse(x==2022, "1", "1"))


aggregation_stacked_bar_chart <- ggplot(df_aggregation_stacked_bar, aes(x=x, y=y, fill=Farm, alpha=alpha_val)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylim(0, 15000) +
  ylab("Vegetables Planted") +
  ggtitle("Vegetables Planted Annually by Three Farms") +
  coord_cartesian( expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio,
        legend.position = "none") +
  scale_alpha_manual(values=c("0.5"=0.5, "1"=1), guide="none") +
  annotate("segment", x=2021.5, xend=2022.5, y=1000, yend=1000, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2021.5, xend=2022.5, y=1300, yend=1300, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2021.5, xend=2022.5, y=2200, yend=2200, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2021.55, xend=2021.55, y=0, yend=2200, size=0.5, color="white", linetype="dashed") +
  annotate("segment", x=2022.45, xend=2022.45, y=0, yend=2200, size=0.5, color="white", linetype="dashed") +
  annotate("label", x=2019, y = 1000, label="C", fontface="bold") +
  annotate("label", x=2019, y = 3500, label="B", fontface="bold") +
  annotate("label", x=2019, y = 9000, label="A", fontface="bold")

aggregation_stacked_bar_chart <- aggregation_stacked_bar_chart + scale_fill_manual(name="Farms", values=c("#31a354", "#addd8e", "#f7fcb9")) 
aggregation_stacked_bar_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=2018, to=2022)
df_A <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=5, replace=TRUE), Lot=rep(c("A"), 5))
df_B <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=5, replace=TRUE), Lot=rep(c("B"), 5))
df_C <- data.frame(x=x_years, y=sample(seq(from=1000, to=5000, by=1000), size=5, replace=TRUE), Lot=rep(c("C"), 5))

df_A$y[length(df_A$y)] <- 500
df_B$y[length(df_B$y)] <- 400
df_C$y[length(df_C$y)] <- 600

df_aggregation_stacked_bar <- rbind(df_A, df_B, df_C)

aggregation_stacked_bar_chart <- ggplot(df_aggregation_stacked_bar, aes(x=x, y=y, fill=Lot)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylab("Number of Cars") +
  ggtitle("Number of Cars in Parking Lots A, B, C") +
  coord_cartesian(ylim=c(0, 15000), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = bar_asp_ratio,
        legend.position = "none") +
  scale_fill_manual(name="Parking Lots", values=c("#d95f0e", "#fec44f", "#fff7bc")) +
  annotate("label", x=2018, y = 2500, label="C", fontface="bold") +
  annotate("label", x=2018, y = 7500, label="B", fontface="bold") +
  annotate("label", x=2018, y = 11500, label="A", fontface="bold")

aggregation_stacked_bar_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_dates <- seq(from=2015, to=2022)
y_sales <- sort(sample(seq(from=500, to=2000, by=2), size=8, replace=TRUE))
y_sales[length(y_sales)] <- 400
df_aggregation_area <- data.frame(x=x_dates, y=y_sales)

aggregation_area_chart <- ggplot(data=df_aggregation_area, aes(x=x, y=y)) +
  geom_area(stat = "identity", fill="tan2") +
  geom_line() +
  geom_point(fill="tan2", color = 'black', shape = 21, size = 2, stroke=1) +
  coord_cartesian(expand = FALSE, clip="off") +
  ylim(0, 1800) +
  ylab("Number of New Employees") +
  ggtitle("Number of New Employees per Year in Company Z") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = line_asp_ratio)

aggregation_area_chart


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
trend_x <- as.double(seq(from=1, to=12, by=0.04))
x_values_A <- as.double(seq(from=1, to=6.5, by=0.04))
x_values_B <- as.double(seq(from=5.5, to=12, by=0.04))
transform_A <- function (x) {
  if (x < 2) {
    return (runif(1, min = 600, max = 1200))
  } else if (x < 4) {
    return (runif(1, min = 700, max = 1500)) 
  }
  return (runif(1, min = 700, max = 1500)) 
}

transform_B <- function (x) {
  if (x < 8) {
    return (runif(1, min = 80, max = 900)) 
  } else if (x < 10) {
    return (runif(1, min = 200, max = 1000)) 
  }
  return (runif(1, min = 350, max = 1100)) 
}

transform_trend <- function (x) {
   if (x < 2) {
    return (runif(1, min = 600, max = 1200))
  } else if (x < 4) {
    return (runif(1, min = 700, max = 1500)) 
  } else if (x <6) {
    return (runif(1, min = 700, max = 1500)) 
  } else if (x < 8) {
    return (runif(1, min = 80, max = 900)) 
  } else if (x < 10) {
    return (runif(1, min = 200, max = 1000)) 
  }
  return (runif(1, min = 350, max = 1100))
   
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_trend <- unlist(lapply(trend_x, transform_trend))
df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Town=rep(c("A"), 6))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Town=rep(c("B"), 163))
df_scatter_simpsons_group <- rbind(df_scatter_A, df_scatter_B)
df_scatter_simpsons_group <- df_scatter_simpsons_group %>%
  mutate(y = y/150)
df_trend <- data.frame(x=trend_x, y=y_values_trend)
df_trend <- df_trend %>%
  mutate(y = y /150)

simpsons_group_scatter_plot <- ggplot() +
  geom_point(data=df_scatter_simpsons_group, aes(x=x, y=y, color=Town)) + 
  geom_smooth(data=df_trend, aes(x=x, y=y), method = lm, color="black") +
  theme_classic() +
  xlab("Average Daily Working Hours") +
  ylab("Happiness Score") +
  ggtitle("Hours Worked vs. Happiness Score for Towns A and B") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Towns", values=c("#8856a7", "#9ebcda"))

simpsons_group_scatter_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- as.double(seq(from=1, to=12, by=0.04))
transform <- function (x) {
  if (x < 2) {
    return (runif(1, min = 350, max = 1100)) 
  } else if (x < 4) {
    return (runif(1, min = 200, max = 1000)) 
  } else if (x < 6) {
    return (runif(1, min = 80, max = 900)) 
  } else if (x < 8) {
    return (runif(1, min = 700, max = 1500)) 
  } else if (x < 10) {
    return (runif(1, min = 700, max = 1500)) 
  }
  return (runif(1, min = 600, max = 1200)) 
}
y_values <- unlist(lapply(x_values, transform))

df_scatter_simpsons <- data.frame(x=x_values, y=y_values)
simpsons_scatter_plot <- ggplot(df_scatter_simpsons, aes(x=x, y=y)) +
  geom_point() + 
  geom_smooth(method = lm, color="black") +
  theme_classic() +
  xlab("Average Daily Working Hours") +
  ylab("Salary ($)") +
  ggtitle("Salary vs. Daily Working Hours for Cities A and B") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio)

simpsons_scatter_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values_A <- as.double(seq(from=0.1, to=3, by=0.02))
x_values_B <- as.double(seq(from=4, to=9, by=0.02))
x_values_C <- as.double(seq(from=1, to=5, by=0.02))
x_values_D <- as.double(seq(from=2, to=8, by=0.02))
transform_A <- function (x) {
  if (x < 2) {
    return (runif(1, min = 50, max = 100)) 
  }
  
  return (runif(1, min = 20, max = 80)) 
}

transform_B <- function (x) {
  if (x < 6) {
    return (runif(1, min = 30, max = 60)) 
  } else if (x < 7) {
    return (runif(1, min = 10, max = 50)) 
  }
  
  return (runif(1, min = 10, max = 40)) 
}

transform_C <- function (x) {
  if (x < 2) {
    return (runif(1, min = 25, max = 55)) 
  } else if (x < 4) {
    return (runif(1, min = 20, max = 76)) 
  }
  return (runif(1, min = 10, max = 75)) 
}
transform_D <- function (x) {
  if (x < 5) {
    return (runif(1, min = 40, max = 69)) 
  } else if (x < 7) {
    return (runif(1, min = 35, max = 65)) 
  }
  return (runif(1, min = 15, max = 49)) 
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_C <- unlist(lapply(x_values_C, transform_C))
y_values_D <- unlist(lapply(x_values_D, transform_D))

df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Species=rep(c("A"), 146))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Species=rep(c("B"), 251))
df_scatter_overplot <- data.frame(x=sample(x_values_C, size=190, replace=FALSE), y=sample(y_values_C, size=190, replace=FALSE), Species=rep(c("A"), 190))
df_scatter_C <- data.frame(x=x_values_C, y=y_values_C, Species=rep(c("C"), 201))
df_scatter_D <- data.frame(x=x_values_D, y=y_values_D, Species=rep(c("D"), 301))

df_scatter_A$x[length(df_scatter_A$x)] <- 5
df_scatter_A$y[length(df_scatter_A$y)] <- 68
df_scatter_C <- df_scatter_C %>% 
  filter(y < 64, y > 25)
df_scatter_A$x[1] <- 5.2 # species A more than 5 lbs
df_scatter_A$y[1] <- 50
df_scatter_B$x[1] <- 5.2 # species B more than 5 lbs
df_scatter_B$y[1] <- 50
df_scatter_D$x[1] <- 5.2 # species D more than 5 lbs
df_scatter_D$y[1] <- 50
df_scatter_C$x[length(df_scatter_C$x)] <- 5.2 # species C more than 5 lbs
df_scatter_C$y[length(df_scatter_C$y)] <- 50
df_scatter_A <- df_scatter_A %>%
  filter(y > 28)
df_scatter_overplot <- df_scatter_overplot %>% 
  filter(y > 28)
df_scatter_C$x[1] <- 0.2
df_scatter_C$y[1] <- 28
df_scatter_C$x[2] <- 0.8
df_scatter_C$y[2] <- 38
df_scatter_C$x[3] <- 0.6
df_scatter_C$y[3] <- 32
df_scatter_C$x[4] <- 1
df_scatter_C$y[4] <- 36
df_scatter_C$x[5] <- 1
df_scatter_C$y[5] <- 35
df_scatter_C$x[6] <- 0.8
df_scatter_C$y[6] <- 30
df_scatter_C$x[7] <- 0.7
df_scatter_C$y[7] <- 42
df_scatter_C$x[8] <- 0.4
df_scatter_C$y[8] <- 38
df_scatter_C$x[9] <- 0.4
df_scatter_C$y[9] <- 35
df_scatter_C$x[10] <- 0.5
df_scatter_C$y[10] <- 30
df_scatter_C$x[11] <- 0.5
df_scatter_C$y[11] <- 24
df_scatter_C$x[12] <- 0.6
df_scatter_C$y[12] <- 26
df_scatter_C$x[13] <- 1
df_scatter_C$y[13] <- 28
df_scatter_C$x[14] <- 0.9
df_scatter_C$y[14] <- 24
df_scatter_all <- rbind(df_scatter_A, df_scatter_B, df_scatter_C, df_scatter_D, df_scatter_overplot)

df_scatter_all <- df_scatter_all %>%
  mutate(y = y / 4)

scatter_plot_line <- ggplot(df_scatter_all, aes(x=x, y=y, color=Species)) +
  geom_point(alpha=0.5, size=4) + 
  theme_classic() +
  xlab("Weight (lbs)") +
  ylab("Speed (mph)") +
  ggtitle("Weight vs. Speed for Four Species") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Species", values=c("#c51b8a", "#fcc5c0", "#7a0177", "#f768a1"))

scatter_plot_line



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values_A <- as.double(seq(from=0.1, to=7, by=0.02))
x_values_B <- as.double(seq(from=4, to=9, by=0.015))
x_values_C <- as.double(seq(from=1, to=5, by=0.02))
x_values_D <- as.double(seq(from=4, to=8, by=0.02))
transform_A <- function (x) {
  if (x < 4) {
    return (runif(1, min = 1, max = 20)) 
  }
  
  return (runif(1, min = 10, max = 28)) 
}

transform_B <- function (x) {
  if (x < 6) {
    return (runif(1, min = 20, max = 30)) 
  } else if (x < 7) {
    return (runif(1, min = 25, max = 35)) 
  }
  
  return (runif(1, min = 30, max = 40)) 
}

transform_C <- function (x) {
  if (x < 2) {
    return (runif(1, min = 10, max = 30)) 
  } else if (x < 4) {
    return (runif(1, min = 15, max = 35)) 
  }
  return (runif(1, min = 10, max = 40)) 
}
transform_D <- function (x) {
  if (x < 5) {
    return (runif(1, min = 10, max = 40)) 
  } else if (x < 7) {
    return (runif(1, min = 20, max = 30)) 
  }
  return (runif(1, min = 15, max = 35)) 
}
y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_C <- unlist(lapply(x_values_C, transform_C))
y_values_D <- unlist(lapply(x_values_D, transform_D))

df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Brand=rep(c("A"), 346))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Brand=rep(c("B"), 334))
df_scatter_overplot <- data.frame(x=x_values_B, y=y_values_B, Brand=rep(c("A"), 334))
df_scatter_C <- data.frame(x=x_values_C, y=y_values_C, Brand=rep(c("C"), 201))
df_scatter_D <- data.frame(x=x_values_D, y=y_values_D, Brand=rep(c("D"), 201))

df_scatter_A <- df_scatter_A %>% 
  filter(x < 5.5)
df_scatter_A$x[1] <- 6
df_scatter_A$y[1] <- 18
df_scatter_A$x[2] <- 6.5
df_scatter_A$y[2] <- 21
df_scatter_A$x[3] <- 6.3
df_scatter_A$y[3] <- 20
df_scatter_A$x[4] <- 7
df_scatter_A$y[4] <- 20
df_scatter_A$x[4] <- 7.2
df_scatter_A$y[4] <- 27

df_scatter_B$x[1] <- 5.5
df_scatter_B$y[1] <- 31
df_scatter_B$x[2] <- 5.8
df_scatter_B$y[2] <- 33
df_scatter_B$x[3] <- 6.5
df_scatter_B$y[3] <- 38
df_scatter_B$x[4] <- 6.8
df_scatter_B$y[4] <- 36
df_scatter_B$x[5] <- 6.9
df_scatter_B$y[5] <- 37
df_scatter_B$x[6] <- 7.8
df_scatter_B$y[6] <- 42
df_scatter_B$x[7] <- 8.2
df_scatter_B$y[7] <- 41
df_scatter_B$x[8] <- 8.5
df_scatter_B$y[8] <- 29
df_scatter_B$x[9] <- 8.4
df_scatter_B$y[9] <- 29.5
df_scatter_B$x[10] <- 8.6
df_scatter_B$y[10] <- 29.5
df_scatter_B$x[11] <- 8.8
df_scatter_B$y[11] <- 28
df_scatter_B$x[12] <- 6.7
df_scatter_B$y[12] <- 37

df_scatter_all <- rbind(df_scatter_A, df_scatter_overplot, df_scatter_B, df_scatter_C, df_scatter_D)

scatter_plot_line <- ggplot(df_scatter_all, aes(x=x, y=y, color=Brand)) +
  geom_point(size=2) + 
  theme_classic() +
  xlab("Weight (lbs)") +
  ylab("Duration (seconds)") +
  ggtitle("Weight vs. Duration for Four Brands of Fireworks in City Z") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Brands", values=c("#016c59", "#1c9099", "#67a9cf", "#d0d1e6"))

scatter_plot_line



## -----------------------------------------------------------------------------------------------------------
set.seed(21)
df_map <- map_data("world")
data_1 <- sample(seq(7000, 10000, 500), size=10000, replace=TRUE)
data_2 <- sample(seq(2000, 6000, 500), size=12000, replace=TRUE)
data_3 <- sample(seq(100, 1000, 500), size=66000, replace=TRUE)
data_4 <- sample(seq(4000, 8000, 500), size=11338, replace=TRUE)
labels <- sample(c(data_1, data_2, data_3, data_4))
df_map <- df_map %>%
  mutate(Cases = labels)

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Cases), size=0.05, color="black") +
  ggtitle("Confirmed Cases for an Unknown Infection") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
    legend.spacing.y = unit(0.5, 'cm')
  ) +
  scale_fill_gradient(name="Confirmed Cases", low="#fdcc8a", high="#d7301f")+
  annotate("label", x=135, y=-25, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-40, y=75, label="C", size=3, fontface="bold") 

map 



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_dates <- seq(as.Date("2016-11-15"), as.Date("2016-12-20"), by="days")
df_selective_line <- data.frame(x=x_dates, y=sort(sample(seq(from=500, to=5000, by=2), size=36, replace=FALSE)))
x_labels <- seq(as.Date("2016-11-15"), as.Date("2016-12-20"), by="5 days")

x_date_labels <- format(x_labels, format="%b %d")
x_date_labels[1] <- ""
x_date_labels[length(x_date_labels)] <- ""

cherry_picking_line_chart <- ggplot(data=df_selective_line, aes(x=x, y=y)) +
    geom_line(stat="identity") + 
    ylab("Sales ($)") +
    ggtitle("Sales over Time in Gift Shop A") +
    scale_x_date(labels=x_date_labels, breaks=x_labels) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))) +
    annotate("text", x=as.Date("2016-11-15"),  y=-492, size=3, label="Nov 15", fontface="bold") +
    annotate("text", x=as.Date("2016-12-20"),  y=-492, size=3, label="Dec 20", fontface="bold") +
    coord_cartesian(ylim=c(0, 6000), expand = TRUE, clip="off") 

cherry_picking_line_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=1997, to=2012)
df_selective_line <- data.frame(x=x_years, y=sample(seq(from=10, to=12, by=0.1), size=16, replace=FALSE))

cherry_picking_line_chart <- ggplot(data=df_selective_line, aes(x=x, y=y)) +
    geom_line(stat="identity") + 
    ylim(0, 25) + 
    ylab("Price ($)") +
    scale_x_continuous(labels=x_years, breaks=x_years) + 
    ggtitle("Average Price of Books over Time in City Z") +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          aspect.ratio = line_asp_ratio,
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
          )

cherry_picking_line_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_map <- us_map(regions = "states")
data_A <- rep(c("A"), 10000)
data_B <- rep(c("B"), 1663)
data_C <- rep(c("C"), 2000)
labels <- sample(c(data_A, data_B, data_C))
df_map <- df_map %>%
  mutate(distribution = sort(labels))

map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=distribution), size=0.08, color="black") +
  ggtitle("Popularity of Three Ice Cream Brands") +
  theme_void() +
  theme(axis.title.x=element_blank(),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = map_asp_ratio)

map <- map + scale_fill_manual(name="Ice Cream Brands", values=c("#8856a7", "#9ebcda", "#e0ecf4"))
map



## -----------------------------------------------------------------------------------------------------------
set.seed(3)
x_values <- c("Trail A", "Trail B", "Trail C")
df_bar_highlight <- data.frame(x=x_values, y=sample(seq(from=1000, to=3000, by=5), size=3,replace=TRUE))

bar_trails <- ggplot(data=df_bar_highlight, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="palegreen4", color="black") + 
  coord_cartesian(expand=FALSE) +
  ylab("Number of Votes") +
  ggtitle("Results on Aug 01, 2022 for Three Hiking Trails in Town Y") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )
bar_trails


## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- as.double(seq(from=10, to=90, by=2))
transform <- function (x) {
  if (x < 20) {
    return (runif(1, min = 1, max = 100)) 
  } else if (x < 30) {
    return (runif(1, min = 50, max = 150)) 
  } else if (x < 40) {
    return (runif(1, min = 100, max = 200)) 
  } else if (x < 50) {
    return (runif(1, min = 100, max = 300)) 
  } else if (x < 60) {
    return (runif(1, min = 180, max = 500)) 
  }
  return (runif(1, min = 300, max = 1000)) 
}
y_values <- unlist(lapply(x_values, transform))

df_scatter_line <- data.frame(x=x_values, y=y_values)
scatter_plot_line <- ggplot(df_scatter_line, aes(x=x, y=y)) +
  geom_point() + 
  geom_smooth(method="lm", se=FALSE, color="black") +
  scale_x_continuous(labels=seq(from=10, to=90, by=5), breaks = seq(from=10, to=90, by=5)) +
  theme_classic() +
  xlab("Temperature (°F)") +
  ylab("Bottles of Water Sold") +
  ggtitle("Temperature vs. Bottles of Water Sold") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio,
        panel.grid.major = element_line())

scatter_plot_line



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
set.seed(3)
x_years <- seq(from=1950, to=1952)
df_point <- data.frame(x=x_years, y=c(30, 50, 40))
x_years_labels <- seq(0, 60, 10)

point_avg <- ggplot(data=df_point, aes(x=x, y=y)) +
  geom_point(size=6, color = "sienna4") + 
  geom_hline(yintercept = c(30), linetype="dashed", size=1) +
  coord_cartesian(xlim=c(1950, 1952), ylim=c(0, 60), expand=TRUE, clip="off") +
  ylab("Number of New Buildings") +
  ggtitle("Number of New Buildings in City Z") +
  scale_y_continuous(labels=x_years_labels, breaks=x_years_labels) +
  scale_x_continuous(labels=x_years, breaks = x_years) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        ) +
  annotate("text", x= 1952.1, y=28, label="Average")
point_avg



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=1880, to=1891, by=1)
df_line <- data.frame(x=x_years, y=sort(sample(seq(from=1000, to=3000, by=100), size=12, replace=FALSE)))
line_chart <- ggplot(data=df_line, aes(x=x, y=y)) +
  geom_line(stat = "identity") +
  ylim(0, 4000)+
  scale_x_continuous(labels = x_years, breaks = x_years) +
  ylab("Number of New Tourists") +
  ggtitle("Decreasing Number of New Tourists in Town Z from 1880 to 1891") +
  coord_cartesian(expand = TRUE) +
  theme_classic() +
  theme(
    axis.title.x=element_blank(),
    aspect.ratio = line_asp_ratio,
    axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- seq(as.Date("2000-01-01"), as.Date("2000-12-01"), by="months")
df_A <- data.frame(x=x_values, y=sort(sample(seq(from=1000, to=3000, by=5), size=12,replace=FALSE)), Store=rep(c("A"), 12))
df_B <- data.frame(x=x_values, y=sort(sample(seq(from=1000, to=3000, by=5), size=12,replace=FALSE), decreasing=TRUE), Store=rep(c("B"), 12))

df_lines <- rbind(df_A, df_B)

lines_chart_highlight <- ggplot(df_lines, aes(x=x, y=y, color=Store)) +
  geom_line(aes(linetype=Store), position = "identity", size=1.5) +
  ylab("Sales ($)") + 
  ggtitle("Monthly Sales for Stores A and B") +
  scale_x_continuous(labels = month_labels, breaks = x_values) +
  coord_cartesian(expand=TRUE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
    ) +
  scale_color_manual(name="Store", values=c("midnightblue", "gray70"))
lines_chart_highlight



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
df2 <- data.frame(x=c('A', 'B'), y=c(5000, 10000))

p<-ggplot(data=df2, aes(x=x, y=y)) +
  geom_bar(stat="identity", fill="thistle4", color="black") + 
  coord_cartesian(ylim=c(0,10000), expand=FALSE) + 
  scale_x_discrete(labels = c("Theater A","Theater B")) + 
  ylab("Number of Visitors") +
  ggtitle("Number of Visitors at Movie Theaters in 2001") +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))
p



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
df_rand <- data.frame(x=seq(as.Date("2001-01-01"), as.Date("2001-01-15"), by="days"), y=c(20,23,25,22,23,26,30,28,33,34,33,35,40,42,45))

x_labels <- format(df_rand$x, format="%b %d")
bar_plot <- ggplot(data=df_rand, aes(x=x, y=y)) +
  geom_bar(
    stat="identity",
    fill="coral3",
    color="black"
    ) +
  coord_cartesian(ylim=c(0,50), expand=FALSE) + 
  scale_x_continuous(labels=x_labels, breaks=df_rand$x) +
  ylab("Number of Traffic Accidents") + 
  ggtitle("Daily Number of Traffic Accidents in State Z") + 
  theme_classic() +
  theme(axis.title.x=element_blank(),
        axis.text.x = element_text(angle=45, vjust=0.5),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
        )

bar_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
dates <- seq(as.Date("2002-07-01"), as.Date("2002-07-03"), by="days")
df_A <- data.frame(x=dates, y=sample(seq(from=10, to=20, by=1), size=3, replace=TRUE), Shop=rep(c("A"), 3))
df_B <- data.frame(x=dates, y=sample(seq(from=20, to=25, by=1), size=3, replace=TRUE), Shop=rep(c("B"), 3))
df_C <- data.frame(x=dates, y=sample(seq(from=5, to=12, by=1), size=3, replace=TRUE), Shop=rep(c("C"), 3))

df_A$y[2] <- 10
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Shop)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylab("Number of Customers") +
  ggtitle("Customers at Three Bike Shops in Three Days in City Z") +
  coord_cartesian(ylim=c(0,60), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Bike Shops", values=c("#8856a7", "#e0ecf4", "#9ebcda")) +
  annotate("label", x=as.Date("2002-07-01"), y = 5, label="C", fontface="bold") +
  annotate("label", x=as.Date("2002-07-01"), y = 20, label="B", fontface="bold") +
  annotate("label", x=as.Date("2002-07-01"), y = 36, label="A", fontface="bold")
stacked_bar_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
dates <- c("Country A", "Country B", "Country C")
df_A <- data.frame(x=dates, y=sample(seq(from=10, to=15, by=1), size=3, replace=TRUE), Advertisement=rep(c("Direct Mail"), 3))
df_B <- data.frame(x=dates, y=sample(seq(from=20, to=25, by=1), size=3, replace=TRUE), Advertisement=rep(c("TV & Radio"), 3))
df_C <- data.frame(x=dates, y=sample(seq(from=30, to=50, by=1), size=3, replace=TRUE), Advertisement=rep(c("Social Media"), 3))

df_A$y[2] <- 10
df_stacked_bar <- rbind(df_A, df_B, df_C)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Advertisement)) +
  geom_bar(position = "stack", stat = "identity", color="black") +
  ylab("Advertising Expense (million $)") +
  ggtitle("Advertising Expense Breakdown of Company Z") +
  coord_cartesian(ylim=c(0,100), expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Advertisement Methods", values=c("#238443", "#78c679", "#c2e699")) +
  annotate("label", x="Country A", y = 10, label="TV & Radio", fontface="bold") +
  annotate("label", x="Country A", y = 40, label="Social Media", fontface="bold") +
  annotate("label", x="Country A", y = 67, label="Direct Mail", fontface="bold")
stacked_bar_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years <- seq(from=2011, to=2015)
df_A <- data.frame(x=x_years, y=sort(sample(seq(from=500, to=1000, by=1), size=5, replace=TRUE)), Brand=rep(c("A"), 5))
df_B <- data.frame(x=x_years, y=sample(seq(from=500, to=2000, by=1), size=5, replace=TRUE), Brand=rep(c("B"), 5))
df_C <- data.frame(x=x_years, y=sort(sample(seq(from=500, to=3000, by=1), size=5, replace=TRUE)), Brand=rep(c("C"), 5))
df_D <- data.frame(x=x_years, y=sample(seq(from=500, to=3000, by=1), size=5, replace=TRUE), Brand=rep(c("D"), 5))

df_stacked_bar <- rbind(df_A, df_B, df_C,df_D)

stacked_bar_chart <- ggplot(df_stacked_bar, aes(x=x, y=y, fill=Brand)) +
  geom_bar(position="fill", stat = "identity", color="black") +
  scale_y_continuous(labels=scales::percent_format()) +
  ylab("Market Share") +
  ggtitle("Market Share of Perfume Brands in City Z") +
  coord_cartesian(expand = FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = bar_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        legend.position = "none") +
  scale_fill_manual(name="Perfume Brands", values=c("#f768a1", "#ae017e", "#fbb4b9", "#feebe2")) +
  annotate("label", x=2011, y = 0.15, label="D", fontface="bold") +
  annotate("label", x=2011, y = 0.45, label="C", fontface="bold") +
  annotate("label", x=2011, y = 0.75, label="B", fontface="bold") +
  annotate("label", x=2011, y = 0.95, label="A", fontface="bold")

stacked_bar_chart



## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_months <- seq(from=1, to=12, by=1)
df_line <- data.frame(x=x_months, y=c(25,27,34,45,55,40,38,36,32,30,27,25))

line_chart <- ggplot(data=df_line, aes(x=x, y=y)) +
  geom_line(stat = "identity") +
  ylim(0,70)+
  scale_x_continuous(labels = month_labels, breaks = x_months) +
  ylab("Number of New Openings") +
  ggtitle("Monthly Number of New Restaurant Openings in County Y in 2000") +
  coord_cartesian(expand = TRUE) +
  theme_classic() +
  theme(
    axis.title.x=element_blank(),
    aspect.ratio = line_asp_ratio,
    axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")))

line_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_years = seq(from=1, to=12)

df_sort_area <- data.frame(x=x_years, y=sort(sample(seq(from=10, to=30, by=2), size=12, replace=TRUE), decreasing=TRUE))
df_sort_area$y[8] <- 22
df_sort_area$y[10] <- 20

sort_area_chart <- ggplot(data=df_sort_area, aes(x=x, y=y)) +
    geom_area(stat = "identity", fill="tomato2") +
    geom_line()+
    ylim(0, 40) +
    scale_x_continuous(labels = month_labels, breaks = x_years) +
    ylab("Number of Beers") +
    ggtitle("Number of Beers Consumed per Month by Person Z in 2005") +
    coord_cartesian(expand = FALSE) +
    theme_classic() +
    theme(axis.title.x=element_blank(),
          axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
          plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
          aspect.ratio = line_asp_ratio)

sort_area_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)

x_values <- seq(from=1, to=12, by=1)

df_A <- data.frame(x=x_values, y=sample(seq(from=2000, to=3000, by=50), size=12, replace=TRUE), Store=rep(c("A"), 12))
df_B <- data.frame(x=x_values, y=sample(seq(from=5000, to=5500, by=50), size=12, replace=TRUE), Store=rep(c("B"), 12))
df_C <- data.frame(x=x_values, y=sample(seq(from=4800, to=5200, by=50), size=12, replace=TRUE), Store=rep(c("C"), 12))

df_area <- rbind(df_A, df_B, df_C)
area_chart <- ggplot(df_area, aes(x=x, y=y, fill=Store, alpha = 0.2)) +
  geom_area() +
  ylab("Sales ($)") + 
  ggtitle("Monthly Sales in Sporting Goods Stores A, B, C in 1995") +
  scale_x_continuous(labels = month_labels, breaks = x_values) + 
  coord_cartesian(ylim=c(0,15000), expand=FALSE) +
  theme_classic() +
  theme(axis.title.x=element_blank(),
        aspect.ratio = line_asp_ratio,
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        panel.grid.major = element_line(), 
        legend.position = "none"
        ) +
  scale_fill_manual(name="Stores", values=c("#a1dab4", "#253494", "#2c7fb8")) +
  annotate("label", x=6.5, y = 12000, label="A", fontface="bold") +
  annotate("label", x=6.5, y = 7500, label="B", fontface="bold") +
  annotate("label", x=6.5, y = 2500, label="C", fontface="bold")
  
area_chart



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
x_values <- seq(from=20000, to=100000, by=500)
x_labels <- c(20000,40000,60000,80000,"100000")
transform <- function (x) {
  return (0.00875*x + 625)
}
y_values <- unlist(lapply(x_values, transform))
y_values <- y_values + rnorm(161, mean = 5, sd=50)

df_scatter <- data.frame(x=x_values, y=y_values)

scatter_plot <- ggplot(df_scatter, aes(x=x, y=y)) +
  geom_point() +
  ylim(600,1600)+
  theme_classic() + 
  scale_x_continuous(labels=x_labels) +
  xlab("Student's Annual Family Income ($)") +
  ylab("SAT Score") +
  ggtitle("SAT Score vs. Annual Family Income for Students in City Z") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio)

scatter_plot



## -----------------------------------------------------------------------------------------------------------
set.seed(123)
trend_x <- as.double(seq(from=1, to=12, by=0.04))
x_values_A <- as.double(seq(from=1, to=6.5, by=0.04))
x_values_B <- as.double(seq(from=5, to=11.5, by=0.04))

transform_A <- function (x) {
  if (x < 2) {
         return (runif(1, min = 80, max = 900)) 
  } else if (x < 4) {
       return (runif(1, min = 200, max = 1000)) 
  }
      return (runif(1, min = 350, max = 1100)) 
}

transform_B <- function (x) {
  if (x < 8) {
    return (runif(1, min = 400, max = 1200))
  } else if (x < 10) {
   return (runif(1, min = 700, max = 1500)) 
  }
  return (runif(1, min = 900, max = 1700))
}

y_values_A <- unlist(lapply(x_values_A, transform_A))
y_values_B <- unlist(lapply(x_values_B, transform_B))
y_values_trend <- unlist(lapply(trend_x, transform_trend))
df_scatter_A <- data.frame(x=x_values_A, y=y_values_A, Town=rep(c("X"), 6))
df_scatter_B <- data.frame(x=x_values_B, y=y_values_B, Town=rep(c("Y"), 163))
df_scatter_simpsons_group <- rbind(df_scatter_A, df_scatter_B)
df_scatter_simpsons_group <- df_scatter_simpsons_group %>%
  mutate(y = y/150)
df_trend <- data.frame(x=trend_x, y=y_values_trend)
df_trend <- df_trend %>%
  mutate(y = y /150)

simpsons_group_scatter_plot <- ggplot() +
  geom_point(data=df_scatter_simpsons_group, aes(x=x, y=y, color=Town)) + 
  theme_classic() +
  xlab("Average Weekly Hours Spent Outdoors") +
  ylab("Sleep Quality Score") +
  ggtitle("Hours Spent Outdoors vs. Sleep Quality Score for Residents in Towns X and Y") +
  theme(axis.title.x = element_text(margin = margin(t=20, r=0, b=0, l=0, unit="pt")),
        axis.title.y = element_text(margin = margin(t=0, r=20, b=0, l=0, unit="pt")),
        plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt")),
        aspect.ratio = scatter_asp_ratio) +
  scale_color_manual(name="Towns", values=c("#253494", "#a1dab4"))

simpsons_group_scatter_plot



## -----------------------------------------------------------------------------------------------------------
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


## -----------------------------------------------------------------------------------------------------------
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



## -----------------------------------------------------------------------------------------------------------
df_map <- us_map(regions = "states")
high <- rep(c("High (100K+)"), 8126)
intermediate <- rep(c("Intermediate (60K - 90K)"), 1537)
low <- rep(c("Low (0 - 50K)"), 4000)
labels <- sample(c(high, intermediate, low))
df_map <- df_map %>%
  mutate(Distribution = sort(labels))
map <- ggplot(df_map, aes(x, y)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.08, color="black") +
  theme_void() +
  ggtitle("Number of Lego Owners") +
  theme(
    aspect.ratio = map_asp_ratio,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Arizona"]))+100000, y=mean(unlist(df_map$y[df_map$full=="Arizona"]))-40000, label=state.abb[grep("Arizona", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Tennessee"])), y=mean(unlist(df_map$y[df_map$full=="Tennessee"]))-10000, label=state.abb[grep("Tennessee", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="North Dakota"]))-50000, y=mean(unlist(df_map$y[df_map$full=="North Dakota"])), label=state.abb[grep("North Dakota", state.name)], size=2, fontface="bold") +
  annotate("label", x=mean(unlist(df_map$x[df_map$full=="Nevada"])), y=mean(unlist(df_map$y[df_map$full=="Nevada"]))+100000, label=state.abb[grep("Nevada", state.name)], size=2, fontface="bold") 
  
map <- map + scale_fill_manual(name="Number of Lego Owners", values=c("#980043", "#dd1c77", "#d7b5d8"))
map


## -----------------------------------------------------------------------------------------------------------
set.seed(3)
df_map <- map_data("world")
high <- rep(c("Very Low"), 36000)
intermediate <- rep(c("Intermediate"), 11338)
low <- rep(c("Low"), 30000)
very_high <- rep(c("High"), 22000)
labels <- sample(c(high, intermediate, low, very_high))
df_map <- df_map %>%
  mutate(Distribution = labels)
df_map$Distribution[df_map$region == "Antarctica"] <- "Very Low"

map <- ggplot(df_map, aes(long, lat)) +
  geom_polygon(aes(group = group, fill=Distribution), size=0.05, color="black") +
  ggtitle("Popularity of Global Chain Restaurant R") +
  theme_void() +
  theme(
    aspect.ratio = 9/16,
    plot.title = element_text(margin = margin(t=0, r=0, b=20, l=0, unit="pt"))
  ) +
  annotate("label", x=-100, y=40, label="A", size=3, fontface="bold") +
  annotate("label", x=100, y=60, label="B", size=3, fontface="bold") +
  annotate("label", x=-50, y=-10, label="C", size=3, fontface="bold") +
  annotate("label", x=-108, y=58, label="D", size=3, fontface="bold") +
  annotate("label", x=-40, y=75, label="E", size=3, fontface="bold")
map <- map + scale_fill_manual(name="Popularity", breaks=c("High", "Intermediate", "Low", "Very Low"), values=c("#2c7fb8", "#41b6c4", "#a1dab4", "#ffffcc"))
map


