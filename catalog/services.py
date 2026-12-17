from catalog.models import Product
from reviews.models import Review


VERIFICATION_WEIGHTS = {
    Review.VerificationLevel.UNVERIFIED: 0.7,
    Review.VerificationLevel.CONTACT_VERIFIED: 1.0,
    Review.VerificationLevel.PURCHASE_VERIFIED: 1.35,
}


def compute_owner_score(reviews, category_avg: float = 4.0, prior: float = 20.0) -> dict:
    review_list = list(reviews)
    count = len(review_list)
    if count == 0:
        return {
            "review_count": 0,
            "raw_avg": None,
            "weighted_score": round(category_avg, 2),
        }

    weighted_sum = 0.0
    total_weight = 0.0
    for rev in review_list:
        w = VERIFICATION_WEIGHTS.get(rev.verification_level, 1.0)
        weighted_sum += rev.rating * w
        total_weight += w

    raw_avg = weighted_sum / total_weight
    bayesian_score = (total_weight * raw_avg + prior * category_avg) / (total_weight + prior)
    return {
        "review_count": count,
        "raw_avg": round(raw_avg, 2),
        "weighted_score": round(bayesian_score, 2),
    }


def evaluate_smartphone_value(product: Product, min_reviews: int = 2) -> dict:
    latest_price = product.price_records.first()
    price_bdt = latest_price.price_bdt if latest_price else None
    approved_reviews = product.reviews.filter(is_approved=True)
    score_data = compute_owner_score(approved_reviews)

    if score_data["review_count"] < min_reviews or price_bdt is None:
        return {
            "product_id": product.id,
            "name": str(product),
            "price_bdt": price_bdt,
            "is_sponsored": product.is_sponsored,
            "review_count": score_data["review_count"],
            "weighted_score": score_data["weighted_score"],
            "verdict": "Not enough data",
            "reason": "Need more approved owner reviews before assigning a value verdict.",
        }

    # Simple price-to-score heuristic for demo purposes (refine with category price bands in Phase 3)
    expected_price_for_score = 12000 + max(0.0, (score_data["weighted_score"] - 3.5)) * 18000
    if price_bdt <= expected_price_for_score * 0.9:
        verdict = "Good value"
        reason = f"Strong owner feedback at ৳{price_bdt:,} with {product.battery_mah}mAh battery."
    elif price_bdt <= expected_price_for_score * 1.15:
        verdict = "Fair"
        reason = f"Priced around market expectations (৳{price_bdt:,}) for its specs."
    else:
        verdict = "Overpriced"
        reason = f"Costs ৳{price_bdt:,} relative to current buyer satisfaction."

    return {
        "product_id": product.id,
        "name": str(product),
        "price_bdt": price_bdt,
        "is_sponsored": product.is_sponsored,
        "review_count": score_data["review_count"],
        "weighted_score": score_data["weighted_score"],
        "verdict": verdict,
        "reason": reason,
    }


def compare_smartphones(slugs: list[str] | None = None) -> list[dict]:
    qs = Product.objects.filter(category__slug="smartphones").prefetch_related("price_records", "reviews")
    if slugs:
        qs = qs.filter(slug__in=slugs)
    return [evaluate_smartphone_value(p) for p in qs]