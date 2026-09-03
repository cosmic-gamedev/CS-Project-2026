CREATE DATABASE GravityRun;
USE GravityRun;
CREATE TABLE Players (
UserID int primary key,
UserName varchar(20),
TotalCoins int,
HighScore int)
CREATE TABLE Leaderboards (
UserID int primary key,
UserName varchar(20),
HighScore int)
