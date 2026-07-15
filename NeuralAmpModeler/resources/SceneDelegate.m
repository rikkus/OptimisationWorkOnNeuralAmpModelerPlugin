#import "SceneDelegate.h"

@implementation SceneDelegate

- (void) scene: (UIScene*) scene
willConnectToSession: (UISceneSession*) session
           options: (UISceneConnectionOptions*) connectionOptions
{
  if (![scene isKindOfClass:[UIWindowScene class]])
    return;

  UIWindowScene* windowScene = (UIWindowScene*) scene;
  UIStoryboard* storyboard = [UIStoryboard storyboardWithName:@"NeuralAmpModeler-iOS" bundle:nil];
  UIViewController* root = [storyboard instantiateInitialViewController];

  self.window = [[UIWindow alloc] initWithWindowScene:windowScene];
  self.window.rootViewController = root;
  [self.window makeKeyAndVisible];
}

@end
