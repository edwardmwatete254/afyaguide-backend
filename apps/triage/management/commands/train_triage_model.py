from django.core.management.base import BaseCommand
from apps.triage.ml.training import train_and_save_model
from apps.triage.ml.inference import invalidate_model_cache


class Command(BaseCommand):
    help = "Train and persist the triage ML model"

    def handle(self, *args, **options):
        self.stdout.write("Training triage model — please wait...")
        metrics = train_and_save_model()

        # Invalidate in-memory cache so new model loads immediately
        invalidate_model_cache()

        self.stdout.write(self.style.SUCCESS("\n✅ Model training complete!\n"))
        self.stdout.write(f"  Dataset size   : {metrics['dataset_size']} samples")
        self.stdout.write(f"  Train / Test   : {metrics['train_size']} / {metrics['test_size']}")
        self.stdout.write(f"  Accuracy       : {metrics['accuracy'] * 100:.1f}%")
        self.stdout.write(f"  F1 (macro)     : {metrics['f1_macro'] * 100:.1f}%")
        self.stdout.write(f"  F1 (weighted)  : {metrics['f1_weighted'] * 100:.1f}%")
        self.stdout.write(f"  CV Accuracy    : {metrics['cv_mean_accuracy'] * 100:.1f}% ± {metrics['cv_std'] * 100:.1f}%")
        self.stdout.write("\n  Per-class results:")
        for cls, scores in metrics.get("per_class", {}).items():
            self.stdout.write(
                f"    {cls.upper():10} precision={scores['precision']:.2f}  "
                f"recall={scores['recall']:.2f}  f1={scores['f1']:.2f}"
            )