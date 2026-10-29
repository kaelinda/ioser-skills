#import <UIKit/UIKit.h>

@interface LegacyController : UIViewController
@end

@implementation LegacyController
- (void)viewDidLoad {
    [super viewDidLoad];
    self.view.layer.contentsScale = [UIScreen
        mainScreen].scale;
    UIEdgeInsets insets = UIEdgeInsetsMake(20, 0, 34, 0);
    self.additionalSafeAreaInsets = insets;
}

- (BOOL)wantsColumns {
    return [[UIDevice currentDevice] userInterfaceIdiom] == UIUserInterfaceIdiomPad;
}
@end
