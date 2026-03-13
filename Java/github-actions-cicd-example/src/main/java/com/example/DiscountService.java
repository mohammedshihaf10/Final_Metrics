package com.example;

public class DiscountService {
    public double calculateDiscount(double amount, boolean seasonal, boolean loyaltyMember) {
        double discount = 0.0;

        if (amount > 200.0) {
            discount += 0.10;
        } else if (amount > 100.0) {
            discount += 0.05;
        }

        if (seasonal) {
            discount += 0.03;
        }

        if (loyaltyMember) {
            discount += 0.02;
        }

        return Math.min(discount, 0.20);
    }

    public double finalPrice(double amount, boolean seasonal, boolean loyaltyMember) {
        double discount = calculateDiscount(amount, seasonal, loyaltyMember);
        return amount - (amount * discount);
    }
}
