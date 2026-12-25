# Flutter ProGuard Rules
-keep class io.flutter.app.** { *; }
-keep class io.flutter.plugin.** { *; }
-keep class io.flutter.util.** { *; }
-keep class io.flutter.view.** { *; }
-keep class io.flutter.** { *; }
-keep class io.flutter.plugins.** { *; }

# Keep native methods and classes used by plugins
-keepclasseswithmembernames class * {
    native <methods>;
}

# Sqflite and SharedPreferences (including AndroidX DataStore & Protobuf)
-keep class com.tekartik.sqflite.** { *; }
-keep class io.flutter.plugins.sharedpreferences.** { *; }
-keep class androidx.datastore.** { *; }
-keepclassmembers class * extends androidx.datastore.preferences.protobuf.GeneratedMessageLite {
    <fields>;
}
-keep class kotlin.Metadata { *; }

# Preserve annotations and attributes
-keepattributes *Annotation*
-keepattributes Signature
-keepattributes InnerClasses
-keepattributes EnclosingMethod

# Suppress warnings for Play Core deferred components
-dontwarn com.google.android.play.core.**

# AndroidX WorkManager, Room (WorkDatabase_Impl) & App Startup (R8 full mode)
-keep class * extends androidx.work.Worker {
    public <init>(android.content.Context, androidx.work.WorkerParameters);
}
-keep class * extends androidx.work.ListenableWorker {
    public <init>(android.content.Context, androidx.work.WorkerParameters);
}
-keep class androidx.work.** { *; }
-keep class * extends androidx.room.RoomDatabase {
    public <init>();
}
-keep class androidx.room.** { *; }
-keep class androidx.startup.** { *; }
-keep class com.netopssolutions.berea_interlineal.UpdateReminderWorker { *; }
-keep class com.netopssolutions.berea_interlineal.BereaFirebaseMessagingService { *; }
-keep class com.netopssolutions.berea_interlineal.BereaInstallResultReceiver { *; }
-keep class com.netopssolutions.berea_interlineal.BereaPackageReplacedReceiver { *; }
-keep class com.netopssolutions.berea_interlineal.DailyReadingAlarmReceiver { *; }
-keep class com.netopssolutions.berea_interlineal.DailyReadingBootReceiver { *; }
-keep class com.netopssolutions.berea_interlineal.DailyReadingRescheduleWorker { *; }
-keep class com.netopssolutions.berea_interlineal.DailyReadingScheduler { *; }
